import frappe

funnel_user_id = 'funnel@chatnext.hybrowlabs.com'


def has_funnel_user():
    funnel_user = frappe.db.exists('User', funnel_user_id)
    if funnel_user:
        return True
    return False


def is_handsake_done():
    funnel_user = frappe.get_doc('User', funnel_user_id)
    if funnel_user.chatnext_api_key and funnel_user.chatnext_api_secret:
        return True
    return False


def check():
    if has_funnel_user() and is_handsake_done():
        return True
    return False


def set_funnel_user():
    has_funnel_user = check()
    if not has_funnel_user:
        raise Exception("Funnel user not found")
    frappe.session.user = funnel_user_id
