# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from datetime import datetime, timedelta


class ChatNextSettings(Document):
    pass


# nextai.nextai.doctype.chatnext_settings.chatnext_settings.is_assistant_enabled
@frappe.whitelist()
def is_assistant_enabled():
    return frappe.db.get_single_value('ChatNext Settings', 'enable_chat_assistant')


# nextai.nextai.doctype.chatnext_settings.chatnext_settings.is_document_search_enabled
@frappe.whitelist()
def is_document_search_enabled():
    return frappe.db.get_single_value('ChatNext Settings', 'enable_document_chat')


# nextai.nextai.doctype.chatnext_settings.chatnext_settings.is_todo_enabled
@frappe.whitelist()
def is_todo_enabled():
    return frappe.db.get_single_value('ChatNext Settings', 'enable_todo_icon') == 1

# nextai.nextai.doctype.chatnext_settings.chatnext_settings.is_screen_record_enabled
@frappe.whitelist()
def is_screen_record_enabled():
    return frappe.db.get_single_value('ChatNext Settings', 'enable_screen_record')

# nextai.nextai.doctype.chatnext_settings.chatnext_settings.is_audio_record_enabled
@frappe.whitelist()
def is_audio_record_enabled():
    return frappe.db.get_single_value('ChatNext Settings', 'enable_audio_record')



from datetime import datetime, timedelta
from frappe import _


@frappe.whitelist()
def clear_logs():
    settings = frappe.get_single("ChatNext Settings")

    if not settings.auto_clear_logs:
        return _("Auto clear logs is disabled. No action taken.")

    number_of_days = settings.number_of_days_to_maintain_log or 30
    cutoff_date = datetime.today() - timedelta(days=number_of_days)
    cutoff_date_string = cutoff_date.strftime("%Y-%m-%d %H:%M:%S")

    delete_funnel_tasks(cutoff_date_string)
    delete_funnel_workflows(cutoff_date_string)

    return _("Logs cleared successfully.")


def delete_funnel_tasks(cutoff_date_string):
    filters = {
        "creation": ("<", cutoff_date_string),
        "execution_status": ("=", "completed")
    }
    frappe.delete_all("Funnel Task", filters)


def delete_funnel_workflows(cutoff_date_string):
    filters = {
        "creation": ("<", cutoff_date_string),
        "status": ("=", "finished")
    }
    frappe.delete_all("Funnel Workflow", filters)




def get_datetime_string(days):
    # Get the current date
    current_date = datetime.now().date()

    # Calculate the date n days ago
    date_n_days_ago = current_date - timedelta(days=days)

    # Format the date as a string
    datetime_string = date_n_days_ago.strftime('%Y-%m-%d 00:00:00')

    return datetime_string