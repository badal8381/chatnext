import frappe


def funnel_list_query(user):
    if not user:
        return "0"

    if user == "Administrator":
        return ""

    user_roles = [
        role_dict["role"]
        for role_dict in frappe.get_all(
            "Has Role", filters={"parent": user}, fields=["role"]
        )
    ]

    if not len(user_roles):
        return "0"

    if "System Manager" in user_roles:
        return ""

    roles_string = ", ".join([f"'{role}'" for role in user_roles])

    condition = f"""
    name in (select parent
               from `tabFunnel Access`
               where can_view = 1
                 and parenttype = 'Funnel'
                 and role in ({roles_string}))
                 or owner = '{user}'
                 and funnel_type != 'Public'
    """
    return condition


def has_super_permission(user):
    if user == "Administrator":
        return True

    user_roles = [
        role_dict["role"]
        for role_dict in frappe.get_all(
            "Has Role", filters={"parent": user}, fields=["role"]
        )
    ]

    if not len(user_roles):
        return False

    if "System Manager" in user_roles:
        return True

    return False


def check_funnel_read_permission(doc, user=None, permission_type=None):
    if not user:
        return False

    if frappe.db.exists(doc.doctype, doc.name):
        doc = frappe.get_doc(doc.doctype, doc.name)

    if has_super_permission(user):
        return True

    if doc.funnel_type == "Public":
        return False

    funnel_access = doc.funnel_access
    if not len(funnel_access):
        return False

    user_roles = [
        role_dict["role"]
        for role_dict in frappe.get_all(
            "Has Role", filters={"parent": user}, fields=["role"]
        )
    ]

    for access in funnel_access:
        if access.role in user_roles and access.can_view:
            return True

    return True
