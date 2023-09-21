# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class UserPassword(Document):
	@frappe.whitelist()
	def add_comment(self, comment_type="Comment", text=None, comment_email=None, comment_by=None):
		comment = super().add_comment(comment_type, text, comment_email, comment_by)
		super().save(ignore_permissions=True)
		return comment
