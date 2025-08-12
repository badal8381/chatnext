import json

import requests

import frappe
from frappe.utils import add_days, now_datetime
from nextai.config.api import API_URL
from nextai.funnel.doctype.funnel.funnel_user import get_funnel_user_id
from nextai.utils import send_authorized_core_request, is_admin_user


# -------------
# for core app
# -------------

def send_handshake_request(payload, request_type, method):
    url = f"{API_URL}/api/method/chatnext_core.chatnext_handshake.{method}"
    headers = {
        'Content-Type': 'application/json',
    }
    response = requests.request(
        request_type, url, headers=headers, data=payload
    )
    return response


def generate_authorization_code(user_id, client):
    # Generate a random authorization code
    if frappe.db.exists('OAuth Authorization Code', {'client': client.name, 'user': user_id, 'validity': 'Valid'}):
        return frappe.get_doc('OAuth Authorization Code', {'client': client.name, 'user': user_id, 'validity': 'Valid'})
    authorization_code = frappe.generate_hash(length=32)
    # Save the authorization code to the database
    auth_code_doc = frappe.new_doc('OAuth Authorization Code')
    auth_code_doc.client = client.name
    auth_code_doc.user = user_id
    auth_code_doc.authorization_code = authorization_code
    auth_code_doc.scopes = client.scopes

    # Get the current datetime object
    now = now_datetime()
    thirty_days_from_now = add_days(now, 30)
    auth_code_doc.expiration_time = thirty_days_from_now
    # auth_code_doc.expires_in = 30
    auth_code_doc.save(ignore_permissions=True)
    auth_code_doc.reload()
    frappe.db.commit()
    # auth_code_doc
    return auth_code_doc


def get_api_access_from_core(auth_code, user_id, redirect_uri):
    host = frappe.get_site_config().get('host_name')
    localhost = frappe.get_site_config().get('localhost_name')
    payload = json.dumps(
        {
            "site_url": host or localhost or "http://localhost:8000",
            "authorization_code": auth_code.authorization_code,
            "client_id": auth_code.client,
            "scopes": auth_code.scopes,
            "redirect_uri": redirect_uri
        }
    )
    response = send_handshake_request(
        payload, "POST", 'create_chatnext_api_access_key'
    )

    if not response.json().get("message"):
        print(response.json())
        frappe.throw("did not receive a valid response from core")

    api_details = response.json().get("message")
    api_key = api_details.get('api_key')
    api_secret = api_details.get('api_secret')
    print(
        {
            'chatnext_api_key': api_key,
            'chatnext_api_secret': api_secret,
        }, user_id
    )
    user = frappe.get_doc('User', user_id)
    user.update(
        {
            'chatnext_api_key': api_key,
            'chatnext_api_secret': api_secret,
        }
    )
    user.save(ignore_permissions=True)
    frappe.db.commit()
    return {
        "success": True,
    }


def is_chatbot_enabled():
    if is_admin_user():
        return True
    user = frappe.session.user
    has_role = frappe.get_all(
        "Has Role", filters={"parent": user, "role": "Chatnext AI User"}
    )
    return len(has_role) > 0


def connect_user_to_core(user_id=None):
    user_id = user_id or frappe.session.user
    first_record = frappe.get_all('OAuth Client', {'app_name': 'ChatNext'})
    client = frappe.get_doc('OAuth Client', first_record[0].name)
    if not client:
        frappe.throw('Unauthorized client')
    auth_code = generate_authorization_code(user_id, client)
    token = get_api_access_from_core(
        auth_code, user_id, client.default_redirect_uri
    )
    raise Exception("sdfhg")
    return token


@frappe.whitelist()
def initiate():
    if not is_chatbot_enabled():
        frappe.throw("User don't have permission to access chatnext ai chatbot")
    try:
        return connect_user_to_core()
    except Exception as e:
        frappe.logger('utils').exception(e)
        return e


# check if chatnext have api data to access chatnext core
@frappe.whitelist()
def check():
    # earlier is was used to check chatnext_api_key, chatnext_api_secret of user in session
    funnel_user_id = get_funnel_user_id()
    if not is_chatbot_enabled():
        return "Does not have enough permission to use this feature. Please contact your admin."
    funnel_user = frappe.get_doc('User', funnel_user_id)
    if funnel_user.chatnext_api_key and funnel_user.chatnext_api_secret:
        return True
    return "Chatnext is setup to use this feature. Please contact your admin."


# check if chatnext core has access to chatnext
@frappe.whitelist()
def validate_core_access():
    pass


# check if chatnext core has access to chatnext
@frappe.whitelist()
def validate():
    user_id = frappe.session.user
    first_record = frappe.get_all('OAuth Client', {'app_name': 'ChatNext'})
    client = frappe.get_doc('OAuth Client', first_record[0].name)
    if not client:
        frappe.throw('Client Not Present')
    host = frappe.get_site_config().get('host_name')
    payload = json.dumps(
        {
            "site_url": host or "http://core.localhost:8000",
            "user_id": user_id,
            "scopes": client.scopes,
        }
    )
    response = send_authorized_core_request(
        payload, "GET", 'chatnext_core.chatnext_handshake.validate_chatnext_token'
    )
    if not response.json().get("message"):
        frappe.throw(response.json())
    return response.json().get("message")
