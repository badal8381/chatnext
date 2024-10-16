import json
from datetime import datetime
from urllib.parse import urlparse

import frappe
import requests

from nextai.config.api import HOST_NAME, WAHA_API_KEY
from nextai.config.api import WAHA_HOST

sent_status_map = {
    'PENDING': 'Sent',
    'SERVER': 'Sent',
    'DEVICE': 'Delivered',
    'READ': 'Read'
}

received_status_map = {
    'SERVER': 'Received',
    'DEVICE': 'Received',
    'READ': 'Marked Read'
}

def handle_session_status_event(data):
    session_doctype = "CN PW Whatsapp Session"
    records = frappe.get_all(session_doctype, fields="*")
    payload = data["payload"]

    record_name = next(
        (obj["name"] for obj in records if obj["session_id"] == data["session"]), None
    )
    session_id = data["session"]
    if record_name:
        if not data["me"]:
            doc = frappe.get_doc(session_doctype, record_name)
            doc.update(
                {
                    "status": payload["status"],
                    "qr_image_link": f"{WAHA_HOST}/api/{session_id}/auth/qr?t = {datetime.now()}",
                }
            )
            doc.save(ignore_permissions=True)
        else:
            if not contact_is_available(data["me"]["id"]):
                save_contact(data["me"]["id"], data["me"]["pushName"])
                doc = frappe.get_doc(session_doctype, record_name)
                doc.update(
                    {
                        "status": payload["status"],
                        "user_id": data["me"]["id"],
                        "user_name": data["me"]["pushName"],
                        "qr_image_link": f"{WAHA_HOST}/api/{session_id}/auth/qr?t = {datetime.now()}",
                    }
                )
                doc.save(ignore_permissions=True)
    else:
        # create new session
        session_data = {
            "status": payload["status"],
            "session_id": session_id,
            "qr_image_link": f"{WAHA_HOST}/api/{session_id}/auth/qr?t = {datetime.now()}",
        }
        doc = frappe.new_doc("CN PW Whatsapp Session")
        doc.update(session_data)
        doc.insert(ignore_permissions=True)


def save_contact(user_id, user_name):
    data = {
        "user_id": user_id,
        "user_name": user_name,
    }
    doc = frappe.new_doc("CN PW Contact")
    doc.update(data)
    doc.insert(ignore_permissions=True)


def save_contact_by_session(user_id, session):
    if not user_id:
        return
    url = f"{WAHA_HOST}/api/contacts?contactId={user_id}&session={session}"
    headers = {
        "X-Api-Key": WAHA_API_KEY,
        "Content-Type": "application/json",
    }
    response = requests.request("GET", url, headers=headers)
    contact_data = response.json()
    user_name = contact_data["pushname"]
    data = {
        "user_id": user_id,
        "user_name": user_name,
    }
    doc = frappe.new_doc("CN PW Contact")
    doc.update(data)
    doc.insert(ignore_permissions=True)


def save_group(session, group_id):
    url = f"{WAHA_HOST}/api/{session}/groups/{group_id}"
    headers = {
        "X-Api-Key": WAHA_API_KEY,
        "Content-Type": "application/json",
    }
    response = requests.request("GET", url, headers=headers)
    group_data = response.json()
    participants = group_data["groupMetadata"]["participants"]
    group_name = (
        group_data.get("name")
        if group_data.get("name")
        else group_data["groupMetadata"]["subject"]
    )
    members = []

    for participant in participants:
        tab = {"user": participant["id"]["user"], "is_admin": participant["isAdmin"]}
        members.append(tab)

    data = {"group_id": group_id, "group_name": group_name, "members": members}

    doc = frappe.new_doc("CN PW Whatsapp Group")
    doc.update(data)
    doc.insert(ignore_permissions=True)


def contact_is_available(contact):
    contact_exists = frappe.db.exists("CN PW Contact", {"user_id": contact})
    return contact_exists


def group_is_available(group_id):
    group_exists = frappe.db.exists("CN PW Whatsapp Group", {"group_id": group_id})
    return group_exists


def download_media(url):
    parsed_url = urlparse(url)
    file_name = parsed_url.path.split("/")[-1]
    headers = {
        "X-Api-Key": WAHA_API_KEY,
        "Content-Type": "application/json",
    }
    response = requests.request("GET", url, headers=headers)

    if response.status_code == 200:
        file_doc = frappe.get_doc(
            {
                "doctype": "File",
                "file_name": file_name,
                "content": response.content,
            }
        ).insert(ignore_permissions=True)
        return file_doc
    else:
        return

def save_message_and_contact_and_group(data, msg_type, user_id):
    print(msg_type, user_id)
    group_suffix = "@g.us"
    session_id = data["session"]
    payload = data["payload"]

    _data = payload["_data"]
    message_id = _data["id"]["id"]
    message_data = None
    if user_id == "status@broadcast":
        return
    author = _data.get("author")
    if group_suffix in user_id:
        author = frappe.get_doc("CN PW Whatsapp Session", session_id).user_id if msg_type == "Outgoing" else _data.get("author")
        if not group_is_available(user_id):
            save_group(session_id, user_id)
        if not contact_is_available(author):
            save_contact_by_session(author, session_id)
    else:
        if not contact_is_available(user_id):
            save_contact_by_session(user_id, session_id)

    ack_name = payload.get('ackName', '')
    message_status = sent_status_map.get(ack_name, 'Unknown') if msg_type == 'Outgoing' else received_status_map.get(ack_name, 'Unknown')
    # TODO: reuse code (message_data object)
    if _data["type"] == "chat":
        message_data = {
            "message_id": message_id,
            "session": session_id,
            "body": payload["body"],
            "user_id": author if user_id.endswith(group_suffix) else user_id,
            "type": msg_type,
            "group_id": user_id if user_id.endswith(group_suffix) else None,
            "conversation_type": (
                "Group" if user_id.endswith(group_suffix) else "Personal"
            ),
            "message_type": "Text",
            "status": message_status
        }
    elif (
        _data["type"] == "image"
        or _data["type"] == "video"
        or _data["type"] == "document"
    ):
        cut_url = payload["media"]["url"].split("3000")[-1]
        url = f"{WAHA_HOST}{cut_url}"
        file_doc = download_media(url)

        message_data = {
            "message_id": message_id,
            "session": session_id,
            "caption": _data["caption"] if "caption" in _data else None,
            "group_id": user_id if user_id.endswith(group_suffix) else None,
            "user_id": author if user_id.endswith(group_suffix) else user_id,
            "type": msg_type,
            "conversation_type": (
                "Group" if user_id.endswith(group_suffix) else "Personal"
            ),
            "message_type": _data["type"].capitalize(),
            "mime_type": payload["media"]["mimetype"],
            "file_name": payload["media"]["filename"],
            "media_url": f"{HOST_NAME}{file_doc.file_url}",
            "status": message_status
        }
    elif _data["type"] == "audio":
        cut_url = payload["media"]["url"].split("3000")[-1]
        url = f"{WAHA_HOST}{cut_url}"
        file_doc = download_media(url)
        message_data = {
            "message_id": message_id,
            "session": session_id,
            "group_id": user_id if user_id.endswith(group_suffix) else None,
            "user_id": author if user_id.endswith(group_suffix) else user_id,
            "type": msg_type,
            "conversation_type": (
                "Group" if user_id.endswith(group_suffix) else "Personal"
            ),
            "message_type": _data["type"].capitalize(),
            "mime_type": payload["media"]["mimetype"],
            "media_url": f"{HOST_NAME}{file_doc.file_url}",
            "status": message_status
        }
    elif _data["type"] == "e2e_notification":
        return

    doc = frappe.new_doc("CN PW Whatsapp Message")
    doc.update(message_data)
    doc.insert(ignore_permissions=True)


def handle_message_event(data):
    if data["payload"]["fromMe"]:
        return
    payload = data["payload"]
    msg_type = "Incoming"
    user_id = payload["from"]
    save_message_and_contact_and_group(data, msg_type, user_id)


def handle_message_any_event(data):
    if not data["payload"]["fromMe"]:
        return
    payload = data["payload"]
    msg_type = "Outgoing"
    user_id = payload["to"]
    save_message_and_contact_and_group(data, msg_type, user_id)


def update_message_status(data):
    payload = data["payload"]
    ack_name = payload.get('ackName')
    if not ack_name:
        return
    _data = payload["_data"]
    message_id = _data["id"]["id"]
    if not frappe.db.exists('CN PW Whatsapp Message', {"message_id": message_id, }):
        return
    wa_message = frappe.get_doc('CN PW Whatsapp Message', {"message_id": message_id, })
    wa_message.status = sent_status_map.get(ack_name, 'Unknown')
    wa_message.save(ignore_permissions=True)


def handle_message_ack_event(data):
    if not data["payload"]["fromMe"]:
        return
    update_message_status(data)


# nextai.api.webhook.personal_whatsapp.handle
@frappe.whitelist(allow_guest=True)
def handle(**kwargs):
    print(json.dumps(kwargs, indent=2))
    try:
        log = frappe.new_doc("CN PW Webhook Log")
        log.update({"payload": json.dumps(kwargs, indent=2)})
        log.insert(ignore_permissions=True)
    except:
        pass
    event = kwargs["event"]
    if event == "session.status":
        handle_session_status_event(kwargs)
    if event == "message":
        handle_message_event(kwargs)
    if event == "message.any":
        handle_message_any_event(kwargs)
    if event == "message.ack":
        handle_message_ack_event(kwargs)
