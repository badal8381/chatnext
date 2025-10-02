
import frappe
from frappe.core.page.permission_manager.permission_manager import get_permissions
from frappe.permissions import setup_custom_perms


def to_permission_dict(permission):
    if not permission:
        return permission
    ptypes = [
        "select", "read", "write", "create", "delete",
        "print", "email", "report", "import", "export", "share"
    ]
    return {ptype: permission[ptype] for ptype in ptypes if ptype in permission}


def get_role_permission(doctype, role):
    doctype_permission = None
    owner_permissions = None

    doc_role_permissions = get_permissions(doctype, role)

    level_0_permissions = [p for p in doc_role_permissions if p['permlevel'] == 0 and not p['if_owner']]
    level_0_owner_permissions = [p for p in doc_role_permissions if p['permlevel'] == 0 and p['if_owner']]
    if level_0_permissions:
        doctype_permission = level_0_permissions[0]
    if level_0_owner_permissions:
        owner_permissions = level_0_owner_permissions[0]

    return doctype_permission, owner_permissions


def save_updated_permission(doctype, role, doctype_permission, if_owner):
    if doctype_permission:
        docperm_name = frappe.db.get_value(
            "Custom DocPerm", dict(parent=doctype, role=role, permlevel=0, if_owner=if_owner)
        )
        if docperm_name:
            custom_docperm = frappe.get_doc("Custom DocPerm", docperm_name)
            for ptype, value in doctype_permission.items():
                custom_docperm.update({ptype: value})
            custom_docperm.save(ignore_permissions=True)
        else:
            custom_docperm = frappe.new_doc("Custom DocPerm")
            custom_docperm.update(
                {
                    "parent": doctype,
                    "role": role,
                    "permlevel": 0,
                    "if_owner": if_owner,
                }
            )
            for ptype, value in doctype_permission.items():
                custom_docperm.update({ptype: value})
            custom_docperm.save(ignore_permissions=True)
    else:
        docperm_name = frappe.db.get_value(
            "Custom DocPerm", dict(parent=doctype, role=role, permlevel=0, if_owner=if_owner)
        )
        if docperm_name:
            frappe.delete_doc(
                "Custom DocPerm",
                docperm_name
            )


@frappe.whitelist()
def save_doctype_permission(doctype, role, permissions):
    frappe.only_for("System Manager")
    setup_custom_perms(doctype)

    permission_doc_name = f"{doctype} - Permissions"
    permission_doc_type = 'DocType Permission'

    field_permissions = permissions.get('field_permissions', {})
    doctype_permission = permissions.get('doctype_permission')
    owner_permissions = permissions.get('owner_permissions')
    row_level_permissions = permissions.get('row_level_permissions')
    auto_assignment_query = permissions.get('auto_assignment_query')

    doctype_permission = to_permission_dict(doctype_permission)
    owner_permissions = to_permission_dict(owner_permissions)

    if frappe.db.exists(permission_doc_type, permission_doc_name):
        permission_doc = frappe.get_doc(permission_doc_type, permission_doc_name)
        if permission_doc.docstatus > 1:
            frappe.throw("Permission document is cancelled cannot be updated")
        if permission_doc.ref_doctype != doctype:
            frappe.throw(f"{permission_doc_name} id being used for {permission_doc.ref_doctype}")
    else:
        permission_doc = frappe.new_doc(permission_doc_type)
        permission_doc.ref_doctype = doctype
        permission_doc.title = permission_doc_name

    permission_doc.field_permissions = [perm for perm in permission_doc.field_permissions if perm.role != role]
    for field, perms in field_permissions.items():
        if perms.get('default'): continue
        permission_doc.append(
            'field_permissions',
            {
                'field': field,
                'role': role,
                'read': perms.get('read', 0),
                'write': perms.get('write', 0),
            }
        )

    permission_doc.conditions = [cond for cond in permission_doc.conditions if cond.role != role]
    if row_level_permissions:
        for row_level_permission in row_level_permissions:
            permission_doc.append(
                'conditions', {
                    'role': role,
                    'perm_level': row_level_permission.get('permission_type', ''),
                    'script': row_level_permission.get('permission_query', ''),
                }
            )

    permission_doc.role_assignment_rules = [cond for cond in permission_doc.role_assignment_rules if cond.role != role]
    if auto_assignment_query and isinstance(auto_assignment_query, str):
        permission_doc.append(
            'role_assignment_rules', {
                'role': role,
                'script': auto_assignment_query,
            }
        )

    permission_doc.flags.ignore_validate_update_after_submit = True
    permission_doc.save()
    if permission_doc.docstatus != 1:
        permission_doc.submit()

    save_updated_permission(doctype, role, doctype_permission, if_owner=0)
    save_updated_permission(doctype, role, owner_permissions, if_owner=1)

    def clear_cache():
        frappe.clear_cache(doctype=doctype)

    frappe.db.after_commit.add(clear_cache)
    return True


@frappe.whitelist()
def get_doctype_permission(doctype, role):
    frappe.only_for("System Manager")

    doctype_permission, owner_permissions = get_role_permission(doctype, role)
    doctype_permission = to_permission_dict(doctype_permission)
    owner_permissions = to_permission_dict(owner_permissions)

    permission_doc_name = f"{doctype} - Permissions"
    permission_doc_type = 'DocType Permission'
    if not frappe.db.exists(permission_doc_type, permission_doc_name):
        return {
            "field_permissions": {},
            "doctype_permission": doctype_permission,
            "owner_permissions": owner_permissions,
            "row_level_permissions": [],
            "auto_assignment_query": None,
        }

    permission_doc = frappe.get_doc(permission_doc_type, permission_doc_name)
    field_permissions = {}

    for perm in permission_doc.field_permissions:
        if perm.role == role:
            field_permissions[perm.field] = {
                'read': perm.read,
                'write': perm.write,
            }

    conditions_for_this_role = [cond for cond in permission_doc.conditions if cond.role == role]
    conditions_for_this_role = [
        {
            'permission_type': row_level_permission.get('perm_level', ''),
            'permission_query': row_level_permission.get('script', ''),
        } for row_level_permission in conditions_for_this_role
    ]

    auto_assignment_query = None
    role_assignment_rules = [cond for cond in permission_doc.role_assignment_rules if cond.role == role]
    if role_assignment_rules:
        auto_assignment_query = role_assignment_rules[0].script

    return {
        "field_permissions": field_permissions,
        "doctype_permission": doctype_permission,
        "owner_permissions": owner_permissions,
        "row_level_permissions": conditions_for_this_role,
        'auto_assignment_query': auto_assignment_query
    }


@frappe.whitelist()
def save_all_permissions(permissions):
    frappe.only_for("System Manager")

    for role, doctypes in permissions.items():
        for doctype, permission_data in doctypes.items():
            save_doctype_permission(doctype, role, permission_data)

    return True


@frappe.whitelist()
def get_managed_doctype_list():
    return set(frappe.get_all('DocType Permission', pluck='ref_doctype'))