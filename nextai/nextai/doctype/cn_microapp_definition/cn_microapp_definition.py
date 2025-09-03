# Copyright (c) 2025, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class CNMicroappDefinition(Document):
	def onload(self):
		"""Populate menu_options when loading existing document if empty"""
		if not self.menu_options:
			self.populate_menu_options()
	
	def before_insert(self):
		if not self.menu_options:
			self.populate_menu_options()
	
	def populate_menu_options(self):
		"""Populate menu_options child table with all available Menu Options"""
		menu_options_list = frappe.get_all("Menu Options", fields=["name"])
		
		for menu_option in menu_options_list:
			self.append("menu_options", {
				"route": menu_option.name,
				"enabled": 1
			})
	
	@frappe.whitelist()
	def refresh_menu_options(self):
		"""Refresh menu_options while preserving enabled status"""
		existing_enabled = {}
		
		if self.menu_options:
			for row in self.menu_options:
				if row.enabled:
					existing_enabled[row.route] = True
		
		self.menu_options = []
		
		menu_options_list = frappe.get_all("Menu Options", fields=["name"])
		
		for menu_option in menu_options_list:
			self.append("menu_options", {
				"route": menu_option.name,
				"enabled": existing_enabled.get(menu_option.name, 0)
			})
		
		return {"message": "Menu options refreshed successfully"}
