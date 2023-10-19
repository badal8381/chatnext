
from frappe.sessions import Session
import frappe

import json

import requests



def create_response(type, message):
    return {
        "msg": type,
        "data": message
    }

def get_host_with_protocol():
    current_host = frappe.get_request_header("Host")
    current_protocol = frappe.get_request_header("X-Forwarded-Proto")

    if current_protocol:
        current_url = f"{current_protocol}://{current_host}"
    else:
        current_url = f"http://{current_host}"
    return current_url


@frappe.whitelist()
def create_session(user):
    try:
        user = frappe.get_doc("User", user)
        settings = frappe.get_doc("ChatNext Settings")
        print()
        # frappe.logger("session").debug("ghjgjhmg")
        session = Session(
            user=user.name,
            resume=False,
            full_name=user.full_name,
            user_type=user.user_type,
        )
        if settings.deeplink_url:
            return settings.deeplink_url + "/login?login=" + session.sid
        return session.sid
    except Exception as e:
        frappe.logger("session").exception(e)

def send_request(url, payload, method="GET", headers=None):
    if headers is None:
        headers = {}
    headers = {
        'Content-Type': 'application/json',
        **headers
    }
    response = requests.request(method, url, headers=headers, data=json.dumps(payload, default=str))
    return response

