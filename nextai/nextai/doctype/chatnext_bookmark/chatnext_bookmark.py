# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class ChatnextBookmark(Document):
	def	before_insert(self):
		existing_chatnext_bookmark = frappe.get_all("Chatnext Bookmark", {
			"user": frappe.session.user,
			"route":self.route,
		})
		if len(existing_chatnext_bookmark):
			frappe.throw("ChatnextBookmark already added") 

		self.user = frappe.session.user

	@frappe.whitelist()
	def get_bookmark_list(obj):
		return [{
			"type": "Custom Bookmark",
				"label": "Custom Bookmark",
				"value": "Custom Bookmark",
				"index": 128.05,
				"match": "Custom Bookmark",
				"route": [
					"Form",
					"Contact Us Settings",
					"Contact Us Settings"
				]
			}]


# {
#   "type": "New",
#   "label": "New Whatsapp Webh<mark>o</mark>o<mark>k</mark> Log",
#   "value": "New Whatsapp Webhook Log",
#   "index": 92.015,
#   "match": "Whatsapp Webhook Log"
# }


