import frappe

# for backward compatibility
funnel_user_id = 'funnel@chatnext.hybrowlabs.com'


def get_funnel_user_id():
    global funnel_user_id
    funnel_user_id = frappe.db.get_single_value('ChatNext Settings', 'funnel_user')
    return funnel_user_id


def has_funnel_user():
    funnel_user = frappe.db.exists('User', get_funnel_user_id())
    if funnel_user:
        return True
    return False


def create_funnel_user(funnel_userid=None):
    funnel_user = frappe.new_doc('User')
    funnel_user.update(
        {
            'email': funnel_userid or get_funnel_user_id(),
            'first_name': "Frappe",
            'last_name': "Automation",
            'user_type': 'System User',
            "roles": [
                {
                    "role": "System Manager"
                }
            ],
        }
    )
    funnel_user.save(ignore_permissions=True)


def is_handshake_done():
    funnel_user = frappe.get_doc('User', get_funnel_user_id())
    if funnel_user.chatnext_api_key and funnel_user.chatnext_api_secret:
        return True
    return False


@frappe.whitelist()
def check():
    if has_funnel_user() and is_handshake_done():
        return True
    return False


@frappe.whitelist()
def handshake():
    if not has_funnel_user():
        create_funnel_user()
        frappe.db.commit()

    chatnext_clients = frappe.get_all('OAuth Client', {'app_name': 'ChatNext'})
    if not chatnext_clients:
        frappe.throw('Unauthorized client')

    # to avoid circular import
    from nextai.core_handshake import get_api_access_from_core, generate_authorization_code

    client = frappe.get_doc('OAuth Client', chatnext_clients[0].name)
    auth_code = generate_authorization_code(get_funnel_user_id(), client)
    token = get_api_access_from_core(auth_code, get_funnel_user_id(), client.default_redirect_uri)
    return token.get("success")
