# Copyright (c) 2024, Hybrowlabs Technologies and contributors
# For license information, please see license.txt
import json

import frappe
import requests
from frappe.model.document import Document
from werkzeug.wrappers import Response

from nextai.config.api import HOST_NAME, WAHA_API_KEY, WAHA_HOST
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
        payload = json.dumps({"name": self.session_id})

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
                "name": self.session_id,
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
        payload = json.dumps({"name": self.session_id})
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


@frappe.whitelist()
def stop_session_if_waha_stopped():
    url = "/ping"
    response = waha_api_dispatcher("GET", url)

    if response:
        return
    doc_type = "CN PW Whatsapp Session"
    sessions = frappe.get_all(doc_type, filters={"status": "WORKING"})
    for session in sessions:
        session_doc = frappe.get_doc(doc_type, session.name)
        session_doc.status = "STOPPED"
        session_doc.save()
    pass
