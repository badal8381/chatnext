# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

from nextai.utils import send_authed_core_request


class ChatNextIntent(Document):
    def before_save(self):
        current_user = frappe.get_doc("User", frappe.session.user)
        cn_key = current_user.get("chatnext_api_key")
        cn_secret = current_user.get("chatnext_api_secret")
        if (not cn_key) or (not cn_secret):
            frappe.throw("You need to authenticate to chatnext to access your data first")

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
        except Exception as e:
            frappe.logger('intent').exception(e)
