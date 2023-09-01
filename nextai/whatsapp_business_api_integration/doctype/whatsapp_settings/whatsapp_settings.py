# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
import random
import string

class WhatsappSettings(Document):
	def onload(self):
		if not self.webhook_verify_token:
			self.db_set('webhook_verify_token',generate_random_string())

	@frappe.whitelist()
	def regenerate_webhook_token(self):
		self.db_set('webhook_verify_token',generate_random_string())


def generate_random_string(length=20):
	characters = string.ascii_letters + string.digits
	random_string = ''.join(random.choice(characters) for _ in range(length))
	return random_string