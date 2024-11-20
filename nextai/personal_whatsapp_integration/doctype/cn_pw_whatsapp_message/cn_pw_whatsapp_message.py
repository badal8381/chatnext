# Copyright (c) 2024, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import json
import random
import time
from datetime import datetime

import frappe
from frappe.model.document import Document
from frappe.utils import now

from nextai.api.webhook.personal_whatsapp import (
    save_contact_by_session,
    contact_is_available,
    group_is_available,
    save_group,
)
from nextai.config.api import HOST_NAME
from nextai.personal_whatsapp_integration.doctype.cn_pw_whatsapp_session.cn_pw_whatsapp_session import (
    check_is_system_manager,
)
from nextai.personal_whatsapp_integration.doctype.utils import waha_api_dispatcher


def format_options(data):
    ids = data.split(",")
    option_list = []
    for id_ in ids:
        trimmed_option = id_.strip()
        option_list.append(trimmed_option)

    return option_list


def format_whatsapp_id(number_or_id):
    if "@" not in number_or_id:
        if len(number_or_id) == 10:
            number_or_id = "91" + number_or_id
        number_or_id = number_or_id + "@c.us"
    return number_or_id


def format_whatsapp_group_id(group_or_id):
    if "@" not in group_or_id:
        group_or_id = group_or_id + "@g.us"
    return group_or_id


class CNPWWhatsappMessage(Document):
    def validate(self):
        if self.message_id:
            existing_message_name = frappe.db.exists(
                "CN PW Whatsapp Message",
                {
                    "session": self.session,
                    "message_id": self.message_id,
                    "user_id": self.user_id,
                },
            )
            if existing_message_name and existing_message_name != self.name:
                raise frappe.ValidationError("Message already exists")

    def before_save(self):
        if self.group_id:
            if not group_is_available(self.group_id):
                save_group(self.session, self.group_id)
            self.group_id = format_whatsapp_group_id(self.group_id)

        if self.media_url:
            if HOST_NAME not in self.media_url:
                self.media_url = f"{HOST_NAME}{self.media_url}"

        if self.user_id:
            if not contact_is_available(self.user_id):
                save_contact_by_session(self.user_id, self.session)
            self.user_id = format_whatsapp_id(self.user_id)

    @frappe.whitelist()
    def send(self):
        url = None
        data = None
        if self.message_type == "Text":
            start_typing_url = "/api/startTyping"
            stop_typing_url = "/api/stopTyping"
            typing_payload = json.dumps(
                {
                    "chatId": (
                        self.group_id
                        if self.conversation_type == "Group"
                        else self.user_id
                    ),
                    "session": self.session,
                }
            )
            url = "/api/sendText"
            data = json.dumps(
                {
                    "chatId": (
                        self.group_id
                        if self.conversation_type == "Group"
                        else self.user_id
                    ),
                    "text": self.body,
                    "session": self.session,
                }
            )
            length_body = len(self.body)
            time_per_letter = random.uniform(0.15, 0.20)
            wait_time = length_body * time_per_letter
            waha_api_dispatcher("POST", start_typing_url, typing_payload)
            time.sleep(wait_time)
            waha_api_dispatcher("POST", stop_typing_url, typing_payload)

        elif self.message_type == "Poll":
            url = "/api/sendPoll"
            data = json.dumps(
                {
                    "chatId": (
                        self.group_id
                        if self.conversation_type == "Group"
                        else self.user_id
                    ),
                    "poll": {
                        "name": self.poll_name,
                        "options": format_options(self.options),
                        "multipleAnswers": self.multiple_answers,
                    },
                    "session": self.session_id,
                }
            )

        elif self.message_type == "Image":

            url = "/api/sendImage"
            data = json.dumps(
                {
                    "chatId": (
                        self.group_id
                        if self.conversation_type == "Group"
                        else self.user_id
                    ),
                    "file": {
                        "mimetype": self.mime_type,
                        "filename": self.file_name,
                        "url": self.media_url,
                    },
                    "caption": self.caption,
                    "session": self.session,
                }
            )

        elif self.message_type == "Video":

            url = "/api/sendVideo"
            data = json.dumps(
                {
                    "chatId": (
                        self.group_id
                        if self.conversation_type == "Group"
                        else self.user_id
                    ),
                    "file": {
                        "mimetype": self.mime_type,
                        "filename": self.file_name,
                        "url": self.media_url,
                    },
                    "caption": self.caption,
                    "session": self.session,
                }
            )

        elif self.message_type == "Audio":

            url = "/api/sendVoice"
            data = json.dumps(
                {
                    "chatId": (
                        self.group_id
                        if self.conversation_type == "Group"
                        else self.user_id
                    ),
                    "file": {
                        "mimetype": self.mime_type,
                        "url": self.media_url,
                    },
                    "session": self.session,
                }
            )

        elif self.message_type == "Document":

            url = "/api/sendFile"
            data = json.dumps(
                {
                    "chatId": (
                        self.group_id
                        if self.conversation_type == "Group"
                        else self.user_id
                    ),
                    "file": {
                        "mimetype": self.mime_type,
                        "filename": self.file_name,
                        "url": self.media_url,
                    },
                    "caption": self.caption,
                    "session": self.session,
                }
            )

        response = waha_api_dispatcher("POST", url, data).json()

        if not response.get("_data", {}).get("id", {}).get("id"):
            raise Exception(json.dumps(response))
        self.delete()
        return response["_data"]["id"]["id"]


def send_personal_whatsapp_message(chat_id: str, session_id: str, body: str):
    group_suffix = "@g.us"
    user_id = frappe.db.get_value(
        "CN PW Whatsapp Session", {"session_id": session_id}, "user_id"
    )
    message_data = {
        "session": session_id,
        "body": body,
        "user_id": (user_id if chat_id.endswith(group_suffix) else chat_id),
        "type": "Outgoing",
        "group_id": chat_id if chat_id.endswith(group_suffix) else None,
        "conversation_type": "Group" if chat_id.endswith(group_suffix) else "Personal",
        "message_type": "Text",
    }
    doc = frappe.new_doc("CN PW Whatsapp Message")
    doc.update(message_data)
    doc.insert(ignore_permissions=True)
    doc.send()
    return True


@frappe.whitelist()
def mark_as_seen(name: str):
    message_doc = frappe.get_doc("CN PW Whatsapp Message", name)
    if message_doc.status != "Received":
        return False
    url = "/api/sendSeen"
    data = json.dumps(
        {
            "chatId": (
                message_doc.group_id
                if message_doc.conversation_type == "Group"
                else message_doc.user_id
            ),
            "session": message_doc.session,
            "messageId": message_doc.message_id,
        }
    )
    waha_api_dispatcher("POST", url, data)
    message_doc.status = "Seen"
    message_doc.save(ignore_permissions=True)
    return True


def send_scheduled_message():
    doc_type = "CN PW Whatsapp Message"
    messages = frappe.get_all(
        doc_type, filters={"status": "Scheduled", "type": "Outgoing"}
    )
    current = now()
    current_datetime = datetime.strptime(current, "%Y-%m-%d %H:%M:%S.%f")
    for message in messages:
        message_doc = frappe.get_doc(doc_type, message.name)
        if message_doc.scheduled_at <= current_datetime:
            message_doc.status = "Unknown"
            message_doc.save()
            message_doc.send()


@frappe.whitelist()
def get_whatsapp_msg(chat_id, session):
    conversation_type = "Group" if chat_id.endswith("@g.us") else "Personal"
    doctype = (
        "CN PW Whatsapp Group" if conversation_type == "Group" else "CN PW Contact"
    )
    user = frappe.session.user
    is_system_manager = check_is_system_manager(user)
    try:
        session_doc = frappe.get_doc("CN PW Whatsapp Session", session)
    except frappe.DoesNotExistError:
        return f"Session {session} does not exist"

    session_has_access = any(
        child.user_assign == user for child in session_doc.session_assign_to
    )
    full_access = any(
        child.user_assign == user and child.all_access == True
        for child in session_doc.session_assign_to
    )
    try:
        contact_doc = frappe.get_doc(doctype, chat_id)
    except frappe.DoesNotExistError:
        return f"{doctype} with ID {chat_id} does not exist"

    chat_assign_field = (
        "group_assign_to" if conversation_type == "Group" else "contact_assign_to"
    )

    chat_access = any(
        child.user_assign == user for child in getattr(contact_doc, chat_assign_field)
    )
    if (
        is_system_manager
        or user == "Administrator"
        or (chat_access and session_has_access)
        or full_access
    ):
        all_chat = frappe.get_all(
            "CN PW Whatsapp Message",
            filters={
                "conversation_type": conversation_type,
                "session": session,
                "group_id" if conversation_type == "Group" else "user_id": chat_id,
            },
            fields=["*"],
        )
        return all_chat

    raise frappe.PermissionError("You are not allowed to see this message")
