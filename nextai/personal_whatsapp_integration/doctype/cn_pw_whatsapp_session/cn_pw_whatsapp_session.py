# Copyright (c) 2024, Hybrowlabs Technologies and contributors
# For license information, please see license.txt
import json

import frappe
import requests
from frappe.model.document import Document
from werkzeug.wrappers import Response

from nextai.config.api import WAHA_API_KEY, WAHA_HOST, HOST_NAME
from nextai.personal_whatsapp_integration.doctype.utils import waha_api_dispatcher


class CNPWWhatsappSession(Document):
    def validate(self):
        if self.default:
            frappe.db.set_value("CN PW Whatsapp Session", {"default": 1}, "default", 0)

    def before_insert(self):
        session_count = frappe.db.count("CN PW Whatsapp Session")
        if session_count == 0:
            self.default = 1

    @frappe.whitelist()
    def logout(self):
        url = "/api/sessions/logout"
        payload = json.dumps({"name": self.name})
        response = waha_api_dispatcher("POST", url, payload)
        if not response.ok:
            return response.text

    @frappe.whitelist()
    def start(self):
        url = "/api/sessions/start"
        webhook_url = (
            f"{HOST_NAME}/api/method/nextai.api.webhook.personal_whatsapp.handle"
        )
        payload = json.dumps(
            {
                "name": self.name,
                "config": {
                    "proxy": None,
                    "noweb": {"store": {"enabled": True, "fullSync": True}},
                    "webhooks": [
                        {
                            "url": webhook_url,
                            "events": [
                                "message.any",
                                "message",
                                "session.status",
                                "message.reaction",
                                "message.ack",
                                "message.revoked",
                                "state.change",
                                "group.join",
                                "group.leave",
                                "presence.update",
                                "poll.vote",
                                "poll.vote.failed",
                                "chat.archive",
                                "call.accepted",
                                "label.deleted",
                                "label.chat.added",
                                "label.chat.deleted",
                            ],
                            "hmac": None,
                            "retries": None,
                            "customHeaders": None,
                        }
                    ],
                    "debug": False,
                },
            }
        )
        response = waha_api_dispatcher("POST", url, payload)
        if not response.ok:
            return response.text

    @frappe.whitelist()
    def stop(self):
        url = "/api/sessions/stop"
        payload = json.dumps({"name": self.name})
        response = waha_api_dispatcher("POST", url, payload)
        if not response.ok:
            return response.text


@frappe.whitelist()
def get_qr_code(url: str):
    updated_url = f"{WAHA_HOST}{url}"
    headers = {
        "X-Api-Key": WAHA_API_KEY,
        "Content-Type": "application/json",
    }
    try:
        response = requests.get(updated_url, headers=headers)
        if response.status_code == 200:
            return Response(
                response.content, mimetype=response.headers.get("Content-Type")
            )
        else:
            frappe.throw(
                f"Failed to fetch image from WAHA. Status code: {response.status_code}"
            )
    except Exception as e:
        frappe.throw(f"Error while fetching image: {str(e)}")


def get_session_present_in_local(local_session, server_session):
    reference_names = {entry["name"] for entry in local_session}
    result = []
    for entry in server_session:
        if entry["name"] in reference_names:
            result.append({"name": entry["name"], "status": entry["status"]})

    return result


def sync_whatsapp_session_with_waha():
    url = "/ping"
    response = waha_api_dispatcher("GET", url)
    if not response:
        return
    doc_type = "CN PW Whatsapp Session"
    local_sessions = frappe.get_all(doc_type)
    get_all_session_url = "/api/sessions"
    session_in_server = waha_api_dispatcher("GET", get_all_session_url).json()
    filtered_sessions = get_session_present_in_local(local_sessions, session_in_server)
    for local_session in local_sessions:
        session_doc = frappe.get_doc(doc_type, local_session.name)
        local_sessions_status = session_doc.status
        session_server_status = next(
            (
                entry["status"]
                for entry in filtered_sessions
                if entry["name"] == local_session.name
            ),
            None,
        )
        running_state = {"WORKING", "STARTING", "SCAN_QR_CODE"}

        if local_sessions_status in running_state:
            if session_server_status in running_state:
                session_doc.status = session_server_status
            else:
                session_doc.start()
        else:
            if session_server_status in running_state:
                session_doc.status = session_server_status
        session_doc.save()


def check_is_system_manager(user):
    roles = frappe.get_roles(user)
    if "System Manager" in roles:
        return True
    else:
        return False


@frappe.whitelist()
def get_selected_session(session):
    user = frappe.session.user
    is_system_manager = check_is_system_manager(user)
    doctype_name = "CN PW Whatsapp Session"
    get_session = frappe.get_doc(
        doctype_name,
        session,
        fields=[
            "name",
            "session_id",
            "user_id",
            "user_name",
            "status",
            "qr_image_link",
        ],
    )
    if is_system_manager or user == "Administrator":
        return get_session
    if any(child.user_assign == user for child in get_session.session_assign_to):
        return get_session


@frappe.whitelist()
def get_assigned_session():
    user = frappe.session.user
    is_system_manager = check_is_system_manager(user)
    doctype_name = "CN PW Whatsapp Session"
    has_access = []
    all_sessions = frappe.get_all(
        doctype_name,
        fields=[
            "name",
            "session_id",
            "user_id",
            "user_name",
            "status",
            "qr_image_link",
        ],
    )
    if is_system_manager or user == "Administrator":
        has_access = all_sessions
        return has_access
    for session in all_sessions:
        session_doc = frappe.get_doc(doctype_name, session.name)
        if any(child.user_assign == user for child in session_doc.session_assign_to):
            has_access.append(
                {
                    "name": session.name,
                    "session_id": session.session_id,
                    "user_id": session.user_id,
                    "user_name": session.user_name,
                    "status": session.status,
                    "image_link": session.qr_image_link,
                }
            )
    return has_access


def get_session_present_in_local(local_session, server_session):
    reference_names = {entry["name"] for entry in local_session}
    result = []
    for entry in server_session:
        if entry["name"] in reference_names:
            result.append({"name": entry["name"], "status": entry["status"]})

    return result


@frappe.whitelist()
def assign_user_to_session(user, session, full_access=False):
    session_doc = frappe.get_doc("CN PW Whatsapp Session", session)
    user_exists = False
    for row in session_doc.session_assign_to:
        if row.user_assign == user:
            user_exists = True
            break
    if not user_exists:
        try:
            session_doc.append(
                "session_assign_to",
                {
                    "user_assign": user,
                    "all_access": True if full_access else False,
                },
            )
            session_doc.save()
            frappe.db.commit()
        except Exception as e:
            return f"Failed to assign user to session: {str(e)}"
        return f"User {user} has been added to the session {session}"
    else:
        return f"User {user} has been already assigned to the session {session}"


@frappe.whitelist()
def un_assign_user_to_session(user, session):
    session_doc = frappe.get_doc("CN PW Whatsapp Session", session)
    user_exists = False
    for row in session_doc.session_assign_to:
        if row.user_assign == user:
            user_exists = True
            break
    if not user_exists:
        return f"User {user} does not exist in the session {session}"
    else:
        try:
            removed = False
            for row in session_doc.session_assign_to:
                if row.user_assign == user:
                    session_doc.remove(row)
                    removed = True
                    break
            if removed:
                session_doc.save()
                frappe.db.commit()
                return f"User {user} has been removed from the session {session}"
            else:
                return f"Error while un-assigning user: {user}"
        except Exception as e:
            return f"Failed to un-assign user: {str(e)}"


@frappe.whitelist()
def start_session(doc_name):
    user = frappe.session.user
    is_system_manager = check_is_system_manager(user)
    session_doc = frappe.get_doc("CN PW Whatsapp Session", doc_name)
    is_started = False
    user_exists = False
    for row in session_doc.session_assign_to:
        if row.user_assign == user:
            user_exists = True
            break
    if user_exists or is_system_manager or user == "Administrator":
        is_started = True
        session_doc.start()
    if is_started:
        return f"Session {doc_name} has been started."
    return f"you Dont Have access to this session {doc_name}."


@frappe.whitelist()
def create_session(session_name):
    user = frappe.session.user
    is_system_manager = check_is_system_manager(user)
    if is_system_manager or user == "Administrator":
        data = {"session_id": session_name}
        doc = frappe.new_doc("CN PW Whatsapp Session")
        doc.update(data)
        doc.insert(ignore_permissions=True)
        doc.start()
        return f"Session {session_name} has been created."

    return "you Dont Have access to create new session."
