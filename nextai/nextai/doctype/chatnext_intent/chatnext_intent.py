# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

from nextai.utils import send_authed_core_request


class ChatNextIntent(Document):
    def on_update(self):
        self.sync_data()

    def sync_data(self):
        try:
            method = "chatnext_core.models.intent.update_utterances"
            payload = {
                'data': frappe.db.get_all("Utterance Table", filters={'parent': self.name},
                                          fields=['utterance', 'parent', 'name'])
            }
            response = send_authed_core_request(payload, 'POST', method, headers={
                "Content-Type": "application/json"
            })
            print(response.text)
        except Exception as e:
            frappe.logger('intent').exception(e)
