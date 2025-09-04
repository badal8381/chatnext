import frappe
from frappe.model.base_document import BaseDocument
from frappe.model.meta import Meta
from frappe.model.meta import get_meta as original_get_meta

GUEST_ROLE = "Guest"
ALL_USER_ROLE = "All"
SYSTEM_USER_ROLE = "Desk User"
ADMIN_ROLE = "Administrator"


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


# {field: permission (0: none, 1: read, 2: write) }
def calculate_field_permissions(self):
    permissions_applicable = frappe.db.sql(
        """
            select name from `tabDocType Permission`
            where ref_doctype = %(ref_doctype)s and
            (testing = 1 or docstatus = 1)
        """, {"ref_doctype": self.name}, pluck=True
    )
    if not permissions_applicable:
        return {}

    applicable_field_permissions = frappe.db.sql(
        """
            select * from `tabDoctype Field Permission`
            where parent in %(doc_permissions)s and
            parenttype = 'DocType Permission' and 
            parentfield = 'field_permissions'
        """, {"doc_permissions": permissions_applicable}, as_dict=1
    )
    if not applicable_field_permissions:
        return {}

    user_roles = get_roles_from_db()

    field_permission_dict = {}
    for field_permission in applicable_field_permissions:
        if field_permission.role not in user_roles:
            continue

        if field_permission.field not in field_permission_dict:
            field_permission_dict[field_permission.field] = 0

        permission_level = 0
        if field_permission.write:
            permission_level = 2
        elif field_permission.read:
            permission_level = 1
        field_permission_dict[field_permission.field] = max(field_permission_dict[field_permission.field], permission_level)

    return field_permission_dict


class EmptyDoc(BaseDocument):

    def __init__(self, d):
        super().__init__(d)


def update_field_perms_levels(self):
    field_permissions = calculate_field_permissions(self)

    # set / reset default permlevel
    for field_doc in self.fields:
        if not hasattr(field_doc, '__real_permlevel'):
            field_doc.__real_permlevel = field_doc.permlevel
        field_doc.permlevel = field_doc.__real_permlevel

    if not field_permissions:
        # remove if default field permissions is implemented
        # keep the default field permissions is set by user
        return

    for field_doc in self.fields:
        if field_doc.fieldname in field_permissions:
            field_doc.permlevel = field_permissions[field_doc.fieldname] + 1000
        else:
            # TODO: implement default field permissions if set
            pass

    # add permission level
    has_custom_perm = False
    for perm in self.permissions:
        if perm.doctype == 'Custom DocPerm':
            has_custom_perm = True
            break

    perm_doctype = 'Custom DocPerm' if has_custom_perm else 'DocPerm'
    has_read_custom_perm = False
    has_write_custom_perm = False

    for perm in self.permissions:
        if perm.doctype == perm_doctype:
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
        self.permissions.append(docperm)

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
        self.permissions.append(docperm)


def add_select_perm_if_has_permission_to_select_field(self):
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


def apply():
    if hasattr(Meta, '_nextai_process') and callable(Meta._nextai_process):
        return

    Meta._nextai_process = Meta.process

    def process(self):
        self._nextai_process()
        try:
            update_field_perms_levels(self)
            add_select_perm_if_has_permission_to_select_field(self)
        except Exception as e:
            print(e)

    Meta.process = process

    def modified_get_meta(*args, **kwargs):
        meta_data = original_get_meta(*args, **kwargs)
        try:
            update_field_perms_levels(meta_data)
            add_select_perm_if_has_permission_to_select_field(meta_data)
        except Exception as e:
            print(e)
        return meta_data

    frappe.model.meta.get_meta = modified_get_meta
    frappe.get_meta = modified_get_meta
