# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

# import frappe
import uuid

import frappe
from frappe.model.document import Document

from nextai.utils import send_authed_core_request


class UtteranceTable(Document):
    def autoname(self):
        self.name = str(uuid.uuid4().hex)

    def after_delete(self):
        # TODO: fix this
        try:
            method = "chatnext_core.models.intent.delete_utterance?utterance=" + str(self.name)
            send_authed_core_request({}, 'POST', method, headers={})
        except Exception as e:
            frappe.logger('utterance').exception(e)
