import frappe

from nextai.core_handshake import get_api_access_from_core, generate_authorization_code

funnel_user_id = 'funnel@chatnext.hybrowlabs.com'


def has_funnel_user():
    funnel_user = frappe.db.exists('User', funnel_user_id)
    if funnel_user:
        return True
    return False


def create_funnel_user():
    funnel_user = frappe.new_doc('User')
    funnel_user.update({
        'email': funnel_user_id,
        'first_name': "ErpNext",
        'last_name': "Automation",
        'user_type': 'System User',
        "roles": [
            {
                "role": "System Manager"
            }
        ],
    })
    funnel_user.save(ignore_permissions=True)


def is_handsake_done():
    funnel_user = frappe.get_doc('User', funnel_user_id)
    if funnel_user.chatnext_api_key and funnel_user.chatnext_api_secret:
        return True
    return False


@frappe.whitelist()
def check():
    if has_funnel_user() and is_handsake_done():
        return True
    return False


@frappe.whitelist()
def handshake():
    if not has_funnel_user():
        create_funnel_user()
    frappe.db.commit()
    first_record = frappe.get_all('OAuth Client', {'app_name': 'ChatNext'})
    client = frappe.get_doc('OAuth Client', first_record[0].name)
    if not client:
        frappe.throw('Unauthorized client')
    auth_code = generate_authorization_code(funnel_user_id, client)
    token = get_api_access_from_core(auth_code, funnel_user_id, client.default_redirect_uri)
    return token.get("success")
