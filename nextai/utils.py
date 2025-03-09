import base64
import json

import requests

import frappe
from frappe.core.api.file import create_new_folder
from frappe.sessions import Session
from frappe.utils.file_manager import save_file
from nextai.config.api import API_URL


def is_admin_user(user_id=None):
    user_id = user_id or frappe.session.user
    if user_id == 'Administrator':
        return True
    has_role = frappe.get_all("Has Role", filters={"parent": user_id, "role": "System Manager"})
    return len(has_role) > 0


def send_authorized_core_request(payload, request_type, method, headers=None):
    if headers is None:
        headers = {}
    user = frappe.get_doc("User", frappe.session.user)
    headers = {
        "Authorization": "Token "
                         + str(user.chatnext_api_key)
                         + ":"
                         + str(user.chatnext_api_secret),
        **headers,
    }

    url = f"{API_URL}/api/method/{method}"
    response = send_request(url, payload, method=request_type, headers=headers)
    return response


def send_authed_core_request(payload, request_type, method, headers=None):
    return send_authorized_core_request(payload, request_type, method, headers)


def send_core_request(payload, request_type, method, headers=None):
    url = f"{API_URL}/api/method/{method}"
    response = send_request(url, payload, method=request_type, headers=headers)
    return response


def create_response(type, message):
    return {"msg": type, "data": message}


def get_host_with_protocol():
    host_name = frappe.get_site_config().get("host_name")
    if host_name:
        return host_name

    try:
        current_host = frappe.get_request_header("Host")
        current_protocol = frappe.get_request_header("X-Forwarded-Proto")

        if current_protocol:
            current_url = f"{current_protocol}://{current_host}"
        else:
            current_url = f"http://{current_host}"
        return current_url
    except:
        return frappe.get_site_config().get("localhost_name", "http://localhost:8000")


@frappe.whitelist()
def create_session(user, host):
    try:
        user = frappe.get_doc("User", user)
        settings = frappe.get_doc("ChatNext Settings")
        print(host)
        session = Session(
            user=user.name,
            resume=False,
            full_name=user.full_name,
            user_type=user.user_type,
        )
        dataString = '{"host":"' + host + '", "login": "' + session.sid + '"}'
        return (
                settings.deeplink_url
                + "/login?loginData="
                + base64.b64encode(dataString.encode("utf-8")).decode()
        )
    except Exception as e:
        frappe.logger("session").exception(e)


def send_request(url, payload, method="GET", headers=None):
    if payload is None:
        payload = {}
    if headers is None:
        headers = {}
    headers = {"Content-Type": "application/json", **headers}
    if method == "POST" or method == "PUT":
        response = requests.request(
            method, url, headers=headers, data=json.dumps(payload, default=str)
        )
    else:
        response = requests.request(method, url, headers=headers)
    return response


def create_folder(folder, parent):
    """Make sure the folder exists and return it's name."""
    new_folder_name = "/".join([parent, folder])

    if not frappe.db.exists("File", new_folder_name):
        create_new_folder(folder, parent)

    return new_folder_name


def create_print_file_url(doctype, docname, file_name, format):
    doctype_folder = create_folder(doctype, "Home")

    html = frappe.get_print(doctype, docname, format)
    pdf_data = frappe.utils.pdf.get_pdf(html)

    pdf_url = save_file(
        file_name, pdf_data, doctype, docname, folder=doctype_folder, is_private=0
    )
    return pdf_url.file_url

def get_translated_doc_name(doctype):
    """Retrieve the translated name of a doctype if available"""
    if not doctype:
        return doctype

    # Get the user's preferred language
    lang = frappe.local.lang or frappe.get_system_settings("language") or "en"

    # Fetch translation from the database without caching
    translated_text = frappe.get_value(
        "Translation",
        {"source_text": doctype, "language": lang},
        "translated_text"
    ) or doctype

    return translated_text
