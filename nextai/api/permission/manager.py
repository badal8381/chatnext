import frappe
from frappe.core.page.permission_manager.permission_manager import get_permissions, update


@frappe.whitelist()
def save_doctype_permission(doctype, role, permissions):
    frappe.only_for("System Manager")

    permission_doc_name = f"{doctype} - Permissions"
    permission_doc_type = 'DocType Permission'

    field_permissions = permissions.get('field_permissions', {})
    doctype_permission = permissions.get('doctype_permission', {})
    owner_permissions = permissions.get('owner_permissions', {})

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

    permission_doc.flags.ignore_validate_update_after_submit = True
    permission_doc.save()
    if permission_doc.docstatus != 1:
        permission_doc.submit()

    for ptype, value in doctype_permission.items():
        update(doctype=doctype, role=role, permlevel=0, if_owner=0, ptype=ptype, value=value)

    print(doctype_permission)

    return True


def to_permission_dict(permission):
    ptypes = [
        "select", "read", "write", "create", "delete",
        "print", "email", "report", "import", "export", "share"
    ]
    return {ptype: permission[ptype] for ptype in ptypes if ptype in permission}


@frappe.whitelist()
def get_doctype_permission(doctype, role):
    frappe.only_for("System Manager")

    doctype_permission = {}
    owner_permissions = {}

    doc_role_permissions = get_permissions(doctype, role)

    level_0_permissions = [p for p in doc_role_permissions if p['permlevel'] == 0 and not p['if_owner']]
    level_0_owner_permissions = [p for p in doc_role_permissions if p['permlevel'] == 0 and p['if_owner']]
    if level_0_permissions:
        doctype_permission = level_0_permissions[0]
    if level_0_owner_permissions:
        doctype_permission = level_0_owner_permissions[0]

    doctype_permission = to_permission_dict(doctype_permission)
    owner_permissions = to_permission_dict(owner_permissions)

    permission_doc_name = f"{doctype} - Permissions"
    permission_doc_type = 'DocType Permission'
    if not frappe.db.exists(permission_doc_type, permission_doc_name):
        return {
            "field_permissions": {},
            "doctype_permission": doctype_permission,
            "owner_permissions": owner_permissions,
        }

    permission_doc = frappe.get_doc(permission_doc_type, permission_doc_name)
    field_permissions = {}

    for perm in permission_doc.field_permissions:
        if perm.role == role:
            field_permissions[perm.field] = {
                'read': perm.read,
                'write': perm.write,
            }

    return {
        "field_permissions": field_permissions,
        "doctype_permission": doctype_permission,
        "owner_permissions": owner_permissions,
    }


@frappe.whitelist()
def save_all_permissions(permissions):
    frappe.only_for("System Manager")

    for role, doctypes in permissions.items():
        for doctype, permission_data in doctypes.items():
            save_doctype_permission(doctype, role, permission_data)

    return True
