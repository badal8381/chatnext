# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class ChatNextSettings(Document):
    pass


# nextai.nextai.doctype.chatnext_settings.chatnext_settings.is_assistant_enabled
@frappe.whitelist()
def is_assistant_enabled():
    return frappe.db.get_single_value('Chatnext Settings', 'enable_chat_assistant')


# nextai.nextai.doctype.chatnext_settings.chatnext_settings.is_document_search_enabled
@frappe.whitelist()
def is_document_search_enabled():
    return frappe.db.get_single_value('Chatnext Settings', 'enable_document_chat')


# nextai.nextai.doctype.chatnext_settings.chatnext_settings.is_todo_enabled
@frappe.whitelist()
def is_todo_enabled():
    return frappe.db.get_single_value('Chatnext Settings', 'enable_todo_icon') == 1

# nextai.nextai.doctype.chatnext_settings.chatnext_settings.is_screen_record_enabled
@frappe.whitelist()
def is_screen_record_enabled():
    return frappe.db.get_single_value('Chatnext Settings', 'enable_screen_record')

# nextai.nextai.doctype.chatnext_settings.chatnext_settings.is_audio_record_enabled
@frappe.whitelist()
def is_audio_record_enabled():
    return frappe.db.get_single_value('Chatnext Settings', 'enable_audio_record')
