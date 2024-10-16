# Copyright (c) 2024, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import json
import random
import time

import frappe
import requests
from frappe.model.document import Document

from nextai.api.webhook.personal_whatsapp import (
    save_contact_by_session,
    contact_is_available,
    group_is_available,
    save_group,
)
from nextai.config.api import WAHA_HOST, HOST_NAME, WAHA_API_KEY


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
        headers = {
            "X-Api-Key": WAHA_API_KEY,
            "Content-Type": "application/json",
        }
        url = None
        data = None
        if self.message_type == "Text":
            start_typing_url = f"{WAHA_HOST}/api/startTyping"
            stop_typing_url = f"{WAHA_HOST}/api/stopTyping"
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
            url = f"{WAHA_HOST}/api/sendText"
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
            requests.request(
                "POST", start_typing_url, headers=headers, data=typing_payload
            )
            time.sleep(wait_time)
            requests.request(
                "POST", stop_typing_url, headers=headers, data=typing_payload
            )

        elif self.message_type == "Poll":
            url = f"{WAHA_HOST}/api/sendPoll"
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

            url = f"{WAHA_HOST}/api/sendImage"
            headers = {
                "X-Api-Key": WAHA_API_KEY,
                "accept": "application/json",
                "Content-Type": "application/json",
            }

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

            url = f"{WAHA_HOST}/api/sendVideo"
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

            url = f"{WAHA_HOST}/api/sendVoice"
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

            url = f"{WAHA_HOST}/api/sendFile"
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

        response = requests.request("POST", url, headers=headers, data=data).json()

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
    url = f"{WAHA_HOST}/api/sendSeen"
    headers = {
        "X-Api-Key": WAHA_API_KEY,
        "Content-Type": "application/json",
    }
    data = {
        "chatId": (
            message_doc.group_id
            if message_doc.conversation_type == "Group"
            else message_doc.user_id
        ),
        "session": message_doc.session,
        "messageId": message_doc.message_id,
    }
    requests.request("POST", url, headers=headers, data=data)
    message_doc.status = "Seen"
    message_doc.save(ignore_permissions=True)
    return True
