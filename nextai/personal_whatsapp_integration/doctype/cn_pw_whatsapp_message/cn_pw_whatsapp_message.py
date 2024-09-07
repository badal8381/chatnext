# Copyright (c) 2024, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import json
import random
import time

import frappe
import requests
from frappe.model.document import Document

from nextai.api.webhook.personal_whatsapp import (
    save_contact,
    contact_is_available,
    group_is_available,
    save_group,
)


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

    def before_save(self):
        if self.group_id:
            if not group_is_available(self.group_id):
                save_group(self.session, self.group_id)
            self.group_id = format_whatsapp_group_id(self.group_id)

        if self.user_id:
            if not contact_is_available(self.user_id):
                save_contact(self.user_id, "")
            self.user_id = format_whatsapp_id(self.user_id)

    def format_options(data):
        ids = data.split(",")
        option_list = []
        for id_ in ids:
            trimmed_option = id_.strip()
            option_list.append(trimmed_option)

        return option_list

    @frappe.whitelist()
    def send(self):

        waha_origin = frappe.db.get_single_value("Whatsapp Settings", "waha_origin")
        headers = {
            "Content-Type": "application/json",
        }
        url = None
        data = None
        if self.message_type == "Text":
            start_typing_url = f"{waha_origin}/api/startTyping"
            stop_typing_url = f"{waha_origin}/api/stopTyping"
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
            url = f"{waha_origin}/api/sendText"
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
            url = f"{waha_origin}/api/sendPoll"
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

            url = f"{waha_origin}/api/sendImage"
            headers = {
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

            url = f"{waha_origin}/api/sendVideo"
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

            url = f"{waha_origin}/api/sendVoice"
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

            url = f"{waha_origin}/api/sendFile"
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
        self.message_id = response["_data"]["id"]["id"]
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
