import frappe
from nextai.core_handshake import initiate
from nextai.funnel.doctype.funnel.funnel_user import create_funnel_user, handshake, get_funnel_user_id

initial_funnel_userid = 'funnel@chatnext.hybrowlabs.com'


def after_migrate():
    funnel_user_id = initial_funnel_userid
    try:
        funnel_user_id = get_funnel_user_id() or initial_funnel_userid
    except:
        pass
    if not frappe.db.exists('User', funnel_user_id):
        create_funnel_user(funnel_user_id)

    settings = frappe.get_single("ChatNext Settings")
    if settings.get("funnel_user") != funnel_user_id or not settings.get("funnel_user"):
        settings.set("funnel_user", funnel_user_id)
        settings.save()
        frappe.db.commit()

        try:
            handshake()
            frappe.db.commit()
            initiate()
        except Exception as e:
            print(e)
            funnel_user = frappe.get_doc('User', funnel_user_id)
            funnel_user.chatnext_api_key = funnel_user.chatnext_api_key or "api_key"
            funnel_user.chatnext_api_secret = funnel_user.chatnext_api_secret or "api_secret"
            funnel_user.save(ignore_permissions=True)

            administrator_user = frappe.get_doc('User', 'Administrator')
            administrator_user.chatnext_api_key = administrator_user.chatnext_api_key or "api_key"
            administrator_user.chatnext_api_secret = administrator_user.chatnext_api_secret or "api_secret"
            administrator_user.save(ignore_permissions=True)
