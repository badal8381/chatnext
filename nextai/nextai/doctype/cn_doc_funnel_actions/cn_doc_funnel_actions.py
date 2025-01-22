# Copyright (c) 2024, Hybrowlabs Technologies and contributors
# For license information, please see license.txt
import frappe
from frappe.model.document import Document


class CNDocFunnelActions(Document):
    def on_update(self):
        target_doc = frappe.get_doc(self.doc_type, self.doc_name)
        target_doc.save(ignore_permissions=True)
        target_doc.notify_update()
