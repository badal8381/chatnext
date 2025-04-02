import json
from datetime import datetime
from urllib.parse import urlparse

import frappe
import requests
from frappe.utils import now

from nextai.personal_whatsapp_integration.doctype.utils import waha_api_dispatcher

sent_status_map = {
    "PENDING": "Sent",
    "SERVER": "Sent",
    "DEVICE": "Delivered",
    "READ": "Read",
}

received_status_map = {
    "SERVER": "Received",
    "DEVICE": "Received",
    "READ": "Marked Read",
}


def handle_session_status_event(data):
    session_doctype = "CN PW Whatsapp Session"
    payload = data["payload"]

    record_name = frappe.db.get_value(
        session_doctype, {"name": data["session"]}, "name"
    )

    session_id = data["session"]
    if record_name:
        if not data["me"]:
            doc = frappe.get_doc(session_doctype, record_name)
            doc.update(
                {
                    "status": payload["status"],
                    "qr_image_link": f"/api/{session_id}/auth/qr?t = {datetime.now()}",
                }
            )
            doc.save(ignore_permissions=True)
        if data["me"]:
            if not is_chat_available(data["me"]["id"]):
                save_contact_by_session(data["me"]["id"], session_id)
            doc = frappe.get_doc(session_doctype, record_name)
            doc.update(
                {
                    "status": payload["status"],
                    "user_id": data["me"]["id"],
                    "user_name": data["me"]["pushName"],
                    "qr_image_link": f"/api/{session_id}/auth/qr?t = {datetime.now()}",
                }
            )
            doc.save(ignore_permissions=True)

    else:
        # create new session
        session_data = {
            "status": payload["status"],
            "session_id": session_id,
            "qr_image_link": f"/api/{session_id}/auth/qr?t = {datetime.now()}",
        }
        doc = frappe.new_doc("CN PW Whatsapp Session")
        doc.update(session_data)
        doc.insert(ignore_permissions=True)


def download_media(url):
    parsed_url = urlparse(url)
    file_name = parsed_url.path.split("/")[-1]
    response = waha_api_dispatcher("GET", url)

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


def download_profile_picture(url):
    parsed_url = urlparse(url)
    file_name = parsed_url.path.split("/")[-1]
    response = requests.request("GET", url)
    if response.status_code == 200:
        file_doc = frappe.get_doc(
            {
                "doctype": "File",
                "file_name": file_name,
                "content": response.content,
            }
        ).insert(ignore_permissions=True)
        return file_doc


def get_profile_picture(session: str, chat_id: str):
    url = f"/api/contacts/profile-picture?session={session}&contactId={chat_id}"
    data = waha_api_dispatcher("GET", url).json()
    profile_picture_url = data.get("profilePictureURL")
    if profile_picture_url:
        return download_profile_picture(profile_picture_url)
    else:
        return None


def save_contact_by_session(user_id, session):
    if not user_id:
        return
    url = f"/api/contacts?contactId={user_id}&session={session}"
    response = waha_api_dispatcher("GET", url)
    contact_data = response.json()

    user_name = contact_data.get("name", contact_data.get("pushname", ""))

    file_doc = get_profile_picture(session, user_id)

    data = {
        "chat_id": user_id,
        "chat_name": user_name,
        "profile_picture": file_doc.get("file_url") if file_doc else None,
        "type": "Contact",
    }

    doc = frappe.new_doc("CN PW Chat")
    doc.update(data)
    doc.insert(ignore_permissions=True)


def save_group(session, group_id):
    if not group_id:
        return
    url = f"/api/{session}/groups/{group_id}"
    response = waha_api_dispatcher("GET", url)
    group_data = response.json()
    participants = []
    file_url = None
    file_doc = get_profile_picture(session, group_id)
    group_name = group_data.get("name")
    if file_doc:
        file_url = file_doc.file_url
    if not group_name:
        group_name = group_name = group_data.get("groupMetadata", {}).get("subject")
    members = []

    for participant in participants:
        tab = {"user": participant["id"]["user"], "is_admin": participant["isAdmin"]}
        members.append(tab)

    data = {
        "chat_id": group_id,
        "chat_name": group_name,
        "profile_picture": file_url,
        "members": members,
        "type": "Group",
    }
    doc = frappe.new_doc("CN PW Chat")
    doc.update(data)
    doc.insert(ignore_permissions=True)


def is_chat_available(contact):
    contact_exists = frappe.db.exists("CN PW Chat", {"chat_id": contact})
    return contact_exists


def update_unread_count(chat_id, session_id):
    chat_doc = frappe.get_doc("CN PW Chat", chat_id)
    entry_found = False
    filters = {"status": "Received"}

    if chat_id.endswith("@c.us"):
        filters["user_id"] = chat_id
    elif chat_id.endswith("@g.us"):
        filters["group_id"] = chat_id
    unread_message_count = frappe.db.count("CN PW Whatsapp Message", filters)
    for entry in chat_doc.unread_count:
        if entry.session == session_id:
            entry.unread_count = unread_message_count
            entry_found = True
            break
    if not entry_found:
        new_entry = {
            "unread_count": unread_message_count,
            "session": session_id,
        }
        chat_doc.append("unread_count", new_entry)
    chat_doc.save(ignore_permissions=True)
    frappe.db.commit()


def update_last_message(
    chat_id,
    session_id,
    message_type,
    send_type,
    message_body=None,
):
    chat_doc = frappe.get_doc("CN PW Chat", chat_id)
    message_time = now()
    entry_found = False
    for entry in chat_doc.last_message:
        if entry.session == session_id:
            entry.message_type = message_type
            entry.message_body = message_body
            entry.message_time = message_time
            entry.type = send_type
            entry_found = True
            break
    if not entry_found:
        new_entry = {
            "session": session_id,
            "message_type": message_type,
            "message_body": message_body,
            "message_time": message_time,
            "type": send_type,
        }
        chat_doc.append("last_message", new_entry)
    chat_doc.save(ignore_permissions=True)
    frappe.db.commit()


def save_message_and_contact_and_group(data, msg_type, user_id):
    group_suffix = "@g.us"
    user_suffix = "@c.us"
    session_id = data["session"]
    payload = data["payload"]
    _data = payload["_data"]
    message_id = _data["id"]["id"]
    author = _data.get("author")
    quoted_msg_id = _data.get("quotedStanzaID")
    if user_id.endswith(group_suffix) or user_id.endswith(user_suffix):
        if user_id.endswith(group_suffix):
            author = (
                frappe.get_doc("CN PW Whatsapp Session", session_id).user_id
                if msg_type == "Outgoing"
                else _data.get("author")
            )
            if not is_chat_available(user_id):
                save_group(session_id, user_id)
            if not is_chat_available(author):
                save_contact_by_session(author, session_id)
        elif user_id.endswith(user_suffix):
            if not is_chat_available(user_id):
                save_contact_by_session(user_id, session_id)

        ack_name = payload.get("ackName", "")
        message_status = (
            sent_status_map.get(ack_name, "Unknown")
            if msg_type == "Outgoing"
            else received_status_map.get(ack_name, "Unknown")
        )

        doc = frappe.new_doc("CN PW Whatsapp Message")
        doc.update(
            {
                "message_id": message_id,
                "session": session_id,
                "group_id": user_id if user_id.endswith(group_suffix) else None,
                "user_id": author if user_id.endswith(group_suffix) else user_id,
                "type": msg_type,
                "conversation_type": (
                    "Group" if user_id.endswith(group_suffix) else "Personal"
                ),
                "status": message_status,
                "quoted_message_id": quoted_msg_id if (quoted_msg_id) else None,
            }
        )
        if quoted_msg_id:
            doc.update(
                {
                    "quoted_message_id": quoted_msg_id,
                }
            )
        message_data = None
        if _data["type"] == "chat":
            message_data = {
                "body": payload["body"],
                "message_type": "Text",
            }
        elif _data["type"] in ["image", "video", "document"]:
            url = payload["media"]["url"].split("3000")[-1]
            file_doc = download_media(url)
            message_data = {
                "caption": _data.get("caption"),
                "message_type": _data["type"].capitalize(),
                "mime_type": payload["media"]["mimetype"],
                "file_name": payload["media"]["filename"],
                "media_url": {file_doc.file_url},
            }
        elif _data["type"] == "audio":
            url = payload["media"]["url"].split("3000")[-1]
            file_doc = download_media(url)
            message_data = {
                "message_type": _data["type"].capitalize(),
                "mime_type": payload["media"]["mimetype"],
                "media_url": {file_doc.file_url},
            }
        elif _data["type"] == "e2e_notification":
            return

        doc.update(message_data)
        doc.insert(ignore_permissions=True)
        update_unread_count(user_id, session_id)
        update_last_message(
            user_id,
            session_id,
            "Text" if _data["type"] == "chat" else _data["type"].capitalize(),
            msg_type,
            payload["body"] if _data["type"] == "chat" else None,
        )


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
    ack_name = payload.get("ackName")
    if not ack_name:
        return
    _data = payload["_data"]
    message_id = _data["id"]["id"]
    if not frappe.db.exists(
        "CN PW Whatsapp Message",
        {
            "message_id": message_id,
        },
    ):
        return
    wa_message = frappe.get_doc(
        "CN PW Whatsapp Message",
        {
            "message_id": message_id,
        },
    )
    wa_message.status = sent_status_map.get(ack_name, "Unknown")
    wa_message.save(ignore_permissions=True)


def handle_message_ack_event(data):
    if not data["payload"]["fromMe"]:
        return
    update_message_status(data)


def handle_chat_archive(data):
    session = data["session"]
    payload = data["payload"]
    chat_id = payload["id"]
    doctype_name = "CN PW Chat"
    chat_doc = frappe.get_doc(doctype_name, chat_id)
    session_exists = any(
        child.session_name == session for child in chat_doc.archived_by
    )
    if payload["archived"]:
        if session_exists:
            return "chat id is already archived"
        else:
            chat_doc.append(
                "archived_by",
                {
                    "session_name": session,
                },
            )
    else:
        if session_exists:
            chat_doc.archived_by = [
                child for child in chat_doc.archived_by if child.session_name != session
            ]
        else:
            return "chat id is not archived"
    chat_doc.save(ignore_permissions=True)


# nextai.api.webhook.personal_whatsapp.handle
@frappe.whitelist(allow_guest=True)
def handle(**kwargs):
    print(kwargs)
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
    if event == "chat.archive":
        handle_chat_archive(kwargs)
