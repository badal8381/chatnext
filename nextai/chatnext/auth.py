import frappe
from frappe.auth import LoginManager
from nextai.core_handshake import generate_authorization_code


def create_oauth_code(user_id):
    first_record = frappe.get_all('OAuth Client', {'app_name': 'ChatNext'})
    client = frappe.get_doc('OAuth Client', first_record[0].name)
    redirect_uri = client.default_redirect_uri

    if not client:
        frappe.throw('Unauthorized client')

    oauth_code = generate_authorization_code(user_id, client)
    return {
        'grant_type': 'authorization_code',
        'code': oauth_code.authorization_code,
        'redirect_uri': redirect_uri,
        "client_id": oauth_code.client,
        "scopes": oauth_code.scopes,
    }


@frappe.whitelist(methods=["POST"], allow_guest=True)
def login(userid: str, password: str):
    login_manager = LoginManager()
    user_id = login_manager.check_password(userid, password)
    auth_code = create_oauth_code(user_id)
    login_manager.login_as(user_id)
    return {
        "success": True,
        "auth_code": auth_code
    }


@frappe.whitelist(methods=["GET"])
def get_cookies():
    user_id = frappe.session.user
    login_manager = LoginManager()
    login_manager.login_as(user_id)
    return {
        "success": True,
    }
