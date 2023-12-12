# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

# import frappe
import uuid
from frappe.model.document import Document


class UtteranceTable(Document):
	def autoname(self):
		self.name = str(uuid.uuid4().hex)


