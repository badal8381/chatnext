# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class ChatnextBookmark(Document):
	def	before_insert(self):
		existing_chatnext_bookmark = frappe.get_all("ChatnextBookmark", {
			"user": frappe.session.user,
			"route":self.route,
		})
		if len(existing_chatnext_bookmark):
			frappe.throw("ChatnextBookmark already added") 

		self.user = frappe.session.user


