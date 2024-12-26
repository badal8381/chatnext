import frappe
from nextai.utils import is_admin_user


@frappe.whitelist()
def can_execute(funnel):
    user_id = frappe.session.user
    if is_admin_user():
        return True

    funnel_access = frappe.get_doc("Funnel", funnel).funnel_access

    filtered_access_list = [access for access in funnel_access if access.can_execute]

    if len(filtered_access_list):
        roles = frappe.get_roles(user_id)

        for access in filtered_access_list:
            if access.role in roles:
                return True

    return False
