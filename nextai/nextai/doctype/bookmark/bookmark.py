# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class Bookmark(Document):
	def	before_insert(self):
		existing_bookmark = frappe.get_all("Bookmark", {
			"user": frappe.session.user,
			"route":self.route,
		})
		if len(existing_bookmark):
			frappe.throw("Bookmark already added") 

		self.user = frappe.session.user


