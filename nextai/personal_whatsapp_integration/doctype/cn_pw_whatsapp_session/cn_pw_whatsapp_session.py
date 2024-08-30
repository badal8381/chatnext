# Copyright (c) 2024, Hybrowlabs Technologies and contributors
# For license information, please see license.txt
import json

import frappe
import requests
from frappe.model.document import Document

from nextai.config.api import HOST_NAME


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
        waha_origin = frappe.db.get_single_value("Whatsapp Settings", "waha_origin")
        url = f"{waha_origin}/api/sessions/logout"
        payload = json.dumps({"name": self.session_id})
        headers = {
            "accept": "*/*",
            "Content-Type": "application/json",
        }

        requests.request("POST", url, headers=headers, data=payload)

    # "message.reaction",
    # "message.any",
    # "message.ack",
    # "message.revoked",
    # "state.change",
    # "group.join",
    # "group.leave",
    # "presence.update",
    # "poll.vote",
    # "poll.vote.failed",
    # "chat.archive",
    # "call.accepted",
    # "label.deleted",
    # "label.chat.added",
    # "label.chat.deleted",
    @frappe.whitelist()
    def start(self):
        waha_origin = frappe.db.get_single_value("Whatsapp Settings", "waha_origin")
        url = f"{waha_origin}/api/sessions/start"
        webhook_url = (
            f"{HOST_NAME}/api/method/nextai.api.webhook.personal_whatsapp.handle"
        )
        payload = json.dumps(
            {
                "name": self.session_id,
                "config": {
                    "proxy": None,
                    "noweb": {"store": {"enabled": True, "fullSync": True}},
                    "webhooks": [
                        {
                            "url": webhook_url,
                            "events": [
                                "message.ack",
                                "message",
                                "session.status",
                                "group.join",
                                "group.leave",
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
        headers = {"Content-Type": "application/json"}
        requests.request("POST", url, headers=headers, data=payload)

    @frappe.whitelist()
    def stop(self):
        waha_origin = frappe.db.get_single_value("Whatsapp Settings", "waha_origin")
        url = f"{waha_origin}/api/sessions/stop"
        payload = json.dumps({"name": self.session_id})
        headers = {
            "Content-Type": "application/json",
        }

        requests.request("POST", url, headers=headers, data=payload)
