# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class Bookmark(Document):
	pass

@frappe.whitelist()
def add_bookmark(route, label):
	exicting_bookmark = frappe.get_all("Bookmark", {
		"user": frappe.session.user,
		"route":route,
	})
	if len(exicting_bookmark):
		return "Bookmark already added"
	Bookmark = frappe.get_doc({
		"doctype": 'Bookmark',
		"user": frappe.session.user,
		"route":route,
		"label": label,
	})
	Bookmark.insert(ignore_permissions=True)
	return "Bookmark added successfully"

