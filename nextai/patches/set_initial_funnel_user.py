import frappe
from nextai.core_handshake import initiate
from nextai.funnel.doctype.funnel.funnel_user import create_funnel_user, handshake

initial_funnel_userid = 'funnel@chatnext.hybrowlabs.com'


def execute():
    if not frappe.db.exists('User', initial_funnel_userid):
        create_funnel_user(initial_funnel_userid)

    settings = frappe.get_single("ChatNext Settings")
    settings.set("funnel_user", initial_funnel_userid)
    settings.save()
    frappe.db.commit()

    try:
        handshake()
        initiate()
    except Exception as e:
        frappe.log_error(e)

        funnel_user = frappe.get_doc('User', initial_funnel_userid)
        funnel_user.chatnext_api_key = funnel_user.chatnext_api_key or "api_key"
        funnel_user.chatnext_api_secret = funnel_user.chatnext_api_secret or "api_secret"
        funnel_user.save(ignore_permissions=True)

        administrator_user = frappe.get_doc('User', 'Administrator')
        administrator_user.chatnext_api_key = administrator_user.chatnext_api_key or "api_key"
        administrator_user.chatnext_api_secret = administrator_user.chatnext_api_secret or "api_secret"
        administrator_user.save(ignore_permissions=True)
