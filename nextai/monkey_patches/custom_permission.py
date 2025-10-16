from typing import Tuple

import frappe
from frappe.model.base_document import BaseDocument
from frappe.model.meta import Meta
from frappe.model.meta import get_meta as original_get_meta
from frappe.utils.safe_exec import safe_exec

GUEST_ROLE = "Guest"
ALL_USER_ROLE = "All"
SYSTEM_USER_ROLE = "Desk User"
ADMIN_ROLE = "Administrator"
meta_cache_key_attr_key = "__last_nextai_cache_key"


def from_getdoctype_api():
    try:
        form_dict = frappe.local.form_dict
        if form_dict.get("cmd") == 'frappe.desk.form.load.getdoctype':
            return True
        return False
    except:
        return False


def can_apply():
    from nextai.util.runtime import get_frappe_runtime_context

    running_context = get_frappe_runtime_context()
    if running_context in ["api", "scheduler", "job"]:
        return True
    return False


def get_permission_managed_doctypes():
    cache = frappe.cache()
    cache_key = f"nextai_custom_permission_managed_doctypes"
    cached_value = cache.get_value(cache_key)
    if cached_value is not None and isinstance(cached_value, list):
        return cached_value
    doctypes = frappe.db.sql_list(
        """
            select ref_doctype from `tabDocType Permission`
            where testing = 1 or docstatus = 1
        """
    )
    cache.set_value(cache_key, doctypes)
    return doctypes


def evaluate_doctype_permission_conditions(user: str, script: str) -> list[str] | str | None:
    _locals = {"user": user, "conditions": ""}
    safe_exec(script, None, _locals)
    if _locals["conditions"]:
        return _locals["conditions"]
    return None


def get_roles_from_db(user=None):
    if not user:
        user = frappe.session.user

    if user == "Guest" or not user:
        return [GUEST_ROLE]

    if user == "Administrator":
        return ['Administrator']
    else:
        roles = frappe.db.sql_list(
            """
                select role from `tabHas Role`
                where parenttype = 'User' and parent = %(user)s
            """, {"user": user}
        )
        roles += [ALL_USER_ROLE, GUEST_ROLE]
        if frappe.db.get_value("User", user or frappe.session.user, "user_type") == "System User":
            roles.append(SYSTEM_USER_ROLE)
        return roles


def get_permissions_and_conditions(doctype) -> Tuple[dict, dict]:
    cache_key = f"custom_permission_and_conditions:{doctype}"
    cache = frappe.cache()
    cached_value = cache.get_value(cache_key)
    if cached_value is not None and isinstance(cached_value, tuple()):
        return cached_value

    permissions_applicable = frappe.db.sql(
        """
            select name from `tabDocType Permission`
            where ref_doctype = %(ref_doctype)s and
            (testing = 1 or docstatus = 1)
        """, {"ref_doctype": doctype}, pluck=True
    )
    if not permissions_applicable:
        permissions_and_conditions = ({}, {})
        cache.set_value(cache_key, permissions_and_conditions)
        return permissions_and_conditions

    doctype_field_permissions = frappe.db.sql(
        """
            select * from `tabDoctype Field Permission`
            where parent in %(doc_permissions)s and
            parenttype = 'DocType Permission' and 
            parentfield = 'field_permissions'
        """, {"doc_permissions": permissions_applicable}, as_dict=1
    )
    if not doctype_field_permissions:
        permissions_and_conditions = ({}, {})
        cache.set_value(cache_key, permissions_and_conditions)
        return permissions_and_conditions

    doctype_field_permission_by_role = {}
    for doctype_field_permission in doctype_field_permissions:
        if doctype_field_permission.role not in doctype_field_permission_by_role:
            doctype_field_permission_by_role[doctype_field_permission.role] = []
        doctype_field_permission_by_role[doctype_field_permission.role].append(doctype_field_permission)

    doctype_permission_conditions = frappe.db.sql(
        """
            select * from `tabDocType Permission Condition`
            where parent in %(parents)s and
            parenttype = 'DocType Permission' and
            parentfield = 'conditions'
        """, {"parents": permissions_applicable}, as_dict=1
    )

    doctype_permission_conditions_by_role = {}
    for doctype_permission_condition in doctype_permission_conditions:
        if doctype_permission_condition.role not in doctype_permission_conditions_by_role:
            doctype_permission_conditions_by_role[doctype_permission_condition.role] = []
        doctype_permission_conditions_by_role[doctype_permission_condition.role].append(doctype_permission_condition)

    permissions_and_conditions = (doctype_field_permission_by_role, doctype_permission_conditions_by_role)
    cache.set_value(cache_key, permissions_and_conditions)
    return permissions_and_conditions


# TODO: add settings/config to decide - if there is permission for a role, then it would restrict by default or not (both row level and field level)
# {field: permission (0: none, 1: read, 2: write) }
def calculate_field_permissions_for_doc(doc):
    doctype = doc.doctype
    docname = doc.name

    user = frappe.session.user
    if not user:
        user = "Guest"

    doctype_field_permission, doctype_permission_conditions = get_permissions_and_conditions(doctype)
    user_roles = get_roles_from_db()

    field_permission_dict = {
        "status": 1
    }
    for target_role in doctype_field_permission:
        if target_role not in user_roles: continue
        applicable_permission_conditions_for_role = doctype_permission_conditions.get(target_role, [])

        # resolve custom queries to match if parent doc is applicable or not
        # TODO: pick script from `DocType Permission Condition`.script, to handle script update done after last permission update
        sql_clause_list = []
        for applicable_permission_condition in applicable_permission_conditions_for_role:
            where_clause = evaluate_doctype_permission_conditions(user, applicable_permission_condition.script)
            if where_clause:
                sql_clause_list.append(where_clause)

        applicable_to_all = len([1 for s in sql_clause_list if s == "true"])
        if sql_clause_list and not applicable_to_all:
            # skip permissions not applicable to current doc
            full_where_clause = f"({') or ('.join(sql_clause_list)})" + (" and (name = %s)" % frappe.db.escape(docname))
            applicable_docs = frappe.db.sql(
                f"""
                    select name from `tab{doctype}` where {full_where_clause}
                """, as_dict=1
            )
            if not applicable_docs: continue

        # find and add applicable field permissions for user's roles
        applicable_field_permissions = doctype_field_permission.get(target_role, [])
        for field_permission in applicable_field_permissions:
            if field_permission.field not in field_permission_dict:
                field_permission_dict[field_permission.field] = 0

            permission_level = 0
            if field_permission.write:
                permission_level = 2
            elif field_permission.read:
                permission_level = 1
            field_permission_dict[field_permission.field] = max(field_permission_dict[field_permission.field], permission_level)

    return field_permission_dict


# TODO: add settings/config to decide - if there is permission for a role, then it would restrict by default or not (both row level and field level)
# {field: permission (0: none, 1: read, 2: write) }
def calculate_field_permissions_for_list(doctype, user):
    # if for opened doctype o list do not restrict, (data is restricted already, frontend field view restriction to be added in js)
    if from_getdoctype_api():
        return {}

    doctype_field_permission, doctype_permission_conditions = get_permissions_and_conditions(doctype)
    user_roles = get_roles_from_db()

    field_restricted_dict = {}
    field_permission_dict = {
        "status": 1,
    }
    for target_role in doctype_field_permission:
        applicable_permission_conditions_for_role = doctype_permission_conditions.get(target_role, [])

        # resolve custom queries to match if parent doc is applicable or not
        # TODO: pick script from `DocType Permission Condition`.script, to handle script update done after last permission update
        sql_clause_list = []
        for applicable_permission_condition in applicable_permission_conditions_for_role:
            where_clause = evaluate_doctype_permission_conditions(user, applicable_permission_condition.script)
            if where_clause:
                sql_clause_list.append(where_clause)

        applicable_to_all_or_none = (not sql_clause_list) or len([1 for s in sql_clause_list if s == "true"])
        if applicable_to_all_or_none:
            if target_role not in user_roles: continue
            # add permissions to restricted dict
            applicable_field_permissions = doctype_field_permission.get(target_role, [])
            for field_permission in applicable_field_permissions:
                if field_permission.field not in field_permission_dict:
                    field_permission_dict[field_permission.field] = 0
                permission_level = 0
                if field_permission.write:
                    permission_level = 2
                elif field_permission.read:
                    permission_level = 1
                field_permission_dict[field_permission.field] = max(field_permission_dict[field_permission.field], permission_level)
        else:
            # find and add applicable field permissions for user's roles
            applicable_field_permissions = doctype_field_permission.get(target_role, [])
            for field_permission in applicable_field_permissions:
                field_restricted_dict[field_permission.field] = 0

    # restrict first then allow for fields of all rows, remaining fields would have full access (or if restricted in any other places)
    return {
        **field_restricted_dict,
        **field_permission_dict
    }


def get_cached_calculated_field_permissions_for_list(doctype):
    user = frappe.session.user
    if not user:
        user = "Guest"

    cache_key = f"custom_field_permissions_for_list:{doctype}:{user}:{from_getdoctype_api()}"
    cached_value = frappe.cache().get_value(cache_key, expires=True)

    if cached_value:
        return cached_value

    field_permissions = calculate_field_permissions_for_list(doctype, user)
    frappe.cache().set_value(cache_key, field_permissions, expires_in_sec=60 * 60)
    return field_permissions


class EmptyDoc(BaseDocument):

    def __init__(self, d):
        super().__init__(d)


def set_reset_meta_field_perms(meta):
    if hasattr(meta, '__original_field_perms'):
        for field_doc in meta.fields:
            if field_doc.fieldname in meta.__original_field_perms:
                field_doc.permlevel = meta.__original_field_perms[field_doc.fieldname]
    else:
        meta.__original_field_perms = {}
        for field_doc in meta.fields:
            meta.__original_field_perms[field_doc.fieldname] = field_doc.permlevel

    # fall back
    for field_doc in meta.fields:
        if field_doc.permlevel > 999:
            field_doc.permlevel = 0


def update_meta_field_perms_levels_to_meta(meta, doc=None):
    set_reset_meta_field_perms(meta)
    if meta.name not in get_permission_managed_doctypes():
        return

    user = frappe.session.user
    if user == "Administrator":
        return

    field_permissions = calculate_field_permissions_for_doc(doc) \
        if doc else get_cached_calculated_field_permissions_for_list(meta.name)

    if not field_permissions:
        # remove if default field permissions is implemented
        # keep the default field permissions is set by user
        return

    for field_doc in meta.fields:
        if field_doc.fieldname in field_permissions:
            field_doc.permlevel = field_permissions[field_doc.fieldname] + 1000

    # add permission level
    has_custom_perm = False
    for perm in meta.permissions:
        if perm.doctype == 'Custom DocPerm':
            has_custom_perm = True
            break

    perm_doctype = 'Custom DocPerm' if has_custom_perm else 'DocPerm'
    has_read_custom_perm = False
    has_write_custom_perm = False

    for perm in meta.permissions:
        if perm.doctype == perm_doctype and perm.role == 'All':
            if perm.permlevel == 1001:
                has_read_custom_perm = True
            elif perm.permlevel == 1002:
                has_write_custom_perm = True

    if not has_read_custom_perm:
        docperm = EmptyDoc(
            {
                'doctype': perm_doctype,
                'read': 1,
                'write': 0,
                'permlevel': 1001,
                'role': 'All'
            }
        )
        meta.permissions.append(docperm)

    if not has_write_custom_perm:
        docperm = EmptyDoc(
            {
                'doctype': perm_doctype,
                'read': 1,
                'write': 1,
                'permlevel': 1002,
                'role': 'All'
            }
        )
        meta.permissions.append(docperm)


def add_select_perm_if_has_permission_to_select_field(self):
    if self.name not in get_permission_managed_doctypes():
        return
    # find all write permitted fields to link fields with current doctype in options
    has_custom_perm = False
    for perm in self.permissions:
        if perm.doctype == 'Custom DocPerm':
            has_custom_perm = True
            break

    perm_doctype = 'Custom DocPerm' if has_custom_perm else 'DocPerm'
    applicable_select_permissions = frappe.db.sql(
        """
            select * from `tabSelect Field Doctype Permission`
            where ref_doctype = %(ref_doctype)s and
            parenttype = 'DocType Permission' and
            parentfield = 'selectable_doctypes'
        """, {"ref_doctype": self.name}, as_dict=1
    )
    for select_permission in applicable_select_permissions:
        has_select_perm = False
        for perm in self.permissions:
            if perm.doctype == perm_doctype \
                    and perm.role == select_permission.role \
                    and perm.select and perm.permlevel == 0:
                has_select_perm = True
                break
        if has_select_perm:
            continue
        docperm = EmptyDoc(
            {
                'doctype': perm_doctype,
                'select': 1,
                'permlevel': 0,
                'role': select_permission.role
            }
        )
        self.permissions.append(docperm)


def cached_meta_data_for_docs(doc, user):
    doctype = doc.doctype
    docname = doc.name
    if doctype not in get_permission_managed_doctypes():
        return original_get_meta(doctype)

    cache_key = f"custom_permission_meta:{doctype}:{docname}:{user}:{from_getdoctype_api()}"
    cached_value = frappe.cache().get_value(cache_key, expires=True)

    if cached_value:
        return cached_value

    meta = original_get_meta(doctype)

    update_meta_field_perms_levels_to_meta(meta, doc)

    frappe.cache().set_value(cache_key, meta, expires_in_sec=60 * 60)
    return meta


def modify_meta_for_list_for_user(meta, user):
    static_cache_key = f"__cached_nextai_meta_data_custom_permission_meta__list__{meta.name}__{user}__{from_getdoctype_api()}"
    if hasattr(meta, meta_cache_key_attr_key) and getattr(meta, meta_cache_key_attr_key) == static_cache_key:
        return meta
    update_meta_field_perms_levels_to_meta(meta)
    add_select_perm_if_has_permission_to_select_field(meta)
    setattr(meta, meta_cache_key_attr_key, static_cache_key)
    return meta


def apply():
    from frappe.model.document import Document

    if hasattr(Document, '_nextai_apply_fieldlevel_read_permissions'):
        return

    # ----------------------------
    #    document meta override
    # -----------------------------
    class CustomDocument(Document):
        __cached_meta_data = None

        # not using `@cached_property` to handle meta creation before name is set, implemented custom cache in stead
        @property
        def meta(self):
            static_cache_key = f"__cached_nextai_meta_data_custom_permission_meta__{self.doctype}__{self.name}__{frappe.session.user}__{from_getdoctype_api()}"
            if self.name and hasattr(self, static_cache_key) and getattr(self, static_cache_key):
                meta_data = getattr(self, static_cache_key)
                if hasattr(meta_data, meta_cache_key_attr_key) and getattr(meta_data, meta_cache_key_attr_key) == static_cache_key:
                    return meta_data

            meta_data = None
            if can_apply() and self.doctype in get_permission_managed_doctypes():
                try:
                    meta_data = cached_meta_data_for_docs(self, frappe.session.user)
                except:
                    meta_data = Meta(self.doctype)
            else:
                meta_data = frappe.model.meta.get_meta(self.doctype)

            setattr(meta_data, meta_cache_key_attr_key, static_cache_key)
            setattr(self, static_cache_key, meta_data)
            return meta_data

    Document.meta = CustomDocument.meta

    # ---------------------------
    #    meta process override
    # ---------------------------
    Meta._nextai_process = Meta.process

    def process(self):
        self._nextai_process()
        if can_apply():
            try:
                modify_meta_for_list_for_user(self, frappe.session.user)
            except:
                pass

    Meta.process = process

    # ----------------------
    #    meta get override
    # ----------------------
    def modified_get_meta(*args, **kwargs):
        meta_data = original_get_meta(*args, **kwargs)
        if can_apply():
            try:
                return modify_meta_for_list_for_user(meta_data, frappe.session.user)
            except:
                pass
        return meta_data

    frappe.model.meta.get_meta = modified_get_meta
    frappe.get_meta = modified_get_meta
