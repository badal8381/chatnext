# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from nextai.funnel.doctype.funnel.funnel_user import get_funnel_user_id, is_handshake_done

from nextai.utils import send_authorized_core_request


class ChatNextIntent(Document):

    def before_save(self):
        if not is_handshake_done():
            frappe.throw(
                "You need to authorize chatnext to create intents. \nGo to funnel builder page and authorize chatnext."
            )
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

    def delete_utterance(self, utterance):
        current_user = frappe.session.user
        frappe.session.user = get_funnel_user_id()
        method = "chatnext_core.models.intent.delete_utterance?utterance=" + str(utterance)
        send_authorized_core_request({}, 'GET', method, headers={})
        frappe.session.user = current_user

    def on_update(self):
        self.sync_data()

    def sync_data(self):
        current_user = frappe.session.user
        frappe.session.user = get_funnel_user_id()
        try:
            method = "chatnext_core.models.intent.update_utterances"
            payload = {
                'data': frappe.db.get_all(
                    "Utterance Table", filters={'parent': self.name},
                    fields=['utterance', 'parent', 'name']
                )
            }
            send_authorized_core_request(
                payload, 'POST', method, headers={
                    "Content-Type": "application/json"
                }
            )
        except Exception as e:
            frappe.logger('intent').exception(e)
        frappe.session.user = current_user
