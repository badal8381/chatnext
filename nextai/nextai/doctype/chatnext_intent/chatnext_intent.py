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
        self.check_deleted_utterances()

    
    def on_trash(self):
        for utterance in self.utterances:
            self.delete_utterance(utterance.name)


    def check_deleted_utterances(self):
        doc = self.get_doc_before_save()
        if doc:
            new_utterances = [i.name for i in self.utterances]
            for utterance in doc.utterances:
                if utterance.name not in new_utterances:
                    self.delete_utterance(utterance.name)

    def delete_utterance(self,utterance):
        method = "chatnext_core.models.intent.delete_utterance?utterance=" + str(utterance)
		send_authed_core_request({}, 'POST', method, headers={})    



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
