import frappe
from frappe.utils import add_days, now_datetime
import requests
import json
from nextai.config.api import API_URL


# nextai.oauth.generate_token
@frappe.whitelist()
def generate_token():
    try:
        user_id = frappe.session.user
        first_record = frappe.get_all('OAuth Client', {'app_name': 'ChatNext'}) 
        client = frappe.get_doc('OAuth Client', first_record[0].name)
        if not client:
            frappe.throw('Unauthorized client')
        auth_code = generate_auth_code(user_id, client)
        token = generate_bearer_token(auth_code, user_id, client)
        resp = set_bearer_token_in_core(token, user_id)
        return token
    except Exception as e:
        frappe.logger('utils').exception(e)
        return e
    
# nextai.oauth.share_token
@frappe.whitelist(allow_guest=True)
def share_token(usr,pwd):
    try:
        frappe.local.login_manager.authenticate(usr,pwd)
        user_id = frappe.local.login_manager.user 
        # user_id = frappe.session.user
        first_record = frappe.get_all('OAuth Client', {'app_name': 'ChatNext'}) 
        client = frappe.get_doc('OAuth Client', first_record[0].name)
        if not client:
            frappe.throw('Unauthorized client')
        auth_code = generate_auth_code(user_id, client)
        token = generate_bearer_token(auth_code, user_id, client)
        try:
            resp = set_bearer_token_in_core(token, user_id)
        except Exception as e:
            frappe.logger('utils').exception(e)
        return {'result':{"token":token}}
    except Exception as e:
        frappe.logger('utils').exception(e)
   


@frappe.whitelist()
def auto_login():
    return frappe.local.login_manager.login_as(frappe.session.user)

def set_bearer_token_in_core(token, user_id):
    host = frappe.get_site_config().get('host_name')
    payload = json.dumps({
        "site_url": host or "http://localhost:8000",
        "user_id": user_id,
        "access_token": token
    })
    response = create_request(payload, "POST", 'create_token')
    return response.json()

def generate_auth_code(user_id, client):
    # Generate an authorization code for the user ID
    authorization_code = generate_authorization_code(user_id, client)
    return authorization_code
    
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
    # auth_code_doc
    return auth_code_doc


    
def generate_bearer_token(auth_code, user_id, client):
    if bearer_token := frappe.db.get_value('OAuth Bearer Token', {'client': client.name, 'user': user_id, 'access_token': auth_code.authorization_code}):
        return bearer_token
    oauth2_bearer_token_doc = frappe.new_doc('OAuth Bearer Token')
    oauth2_bearer_token_doc.user = user_id
    oauth2_bearer_token_doc.client = client.name
    oauth2_bearer_token_doc.scopes = client.scopes
    oauth2_bearer_token_doc.access_token = auth_code.authorization_code
    now = now_datetime()
    thirty_days_from_now = add_days(now, 30)
    oauth2_bearer_token_doc.expiration_time = thirty_days_from_now
    oauth2_bearer_token_doc.expires_in = 30
    oauth2_bearer_token_doc.save(ignore_permissions=True)
    return auth_code.authorization_code

@frappe.whitelist()
def authenticate():
    """
        -> Verify If the Auth Token Is Present In ChatNext - Core
    """
    user_id = frappe.session.user
    first_record = frappe.get_all('OAuth Client', {'app_name': 'ChatNext'})
    client = frappe.get_doc('OAuth Client', first_record[0].name)
    if not client:
        frappe.throw('Unauthorized client')
    host = frappe.get_site_config().get('host_name')
    payload = json.dumps({
        "site_url": host or "http://localhost:8000",
        "user_id": user_id
    })
    response = create_request(payload, "GET", 'verify')
    return response.json()

def create_request(payload, request_type, method):    
    url = f"{API_URL}/api/method/chatnext_core.api.{method}"
    headers = {
        'Content-Type': 'application/json',
    }
    response = requests.request(request_type, url, headers=headers, data=payload)
    return response