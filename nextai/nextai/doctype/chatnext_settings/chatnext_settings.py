# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

from datetime import datetime, timedelta

import frappe
from frappe.model.document import Document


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


def get_deletable_funnel_tasks(statuses: list[str], modified_before):
    return frappe.db.sql('''
        select name
        from `tabFunnel Task`
        where name not in (
            select parent_task
               from `tabFunnel Task`
               where parent_task is not null
                 and parent_task != ''
        )  and execution_status in %(statuses)s and modified < %(modified_before)s
    ''', values={
        "statuses": statuses,
        'modified_before': modified_before
    }, as_dict=True)


def delete_funnel_tasks(statuses: list[str], days_interval):
    cutoff_date = datetime.today() - timedelta(days=days_interval)
    cutoff_date_string = cutoff_date.strftime("%Y-%m-%d %H:%M:%S")

    deleted_tasks_count = 0
    tasks_to_delete = get_deletable_funnel_tasks(statuses, cutoff_date_string)
    while tasks_to_delete:
        print(statuses, tasks_to_delete)
        deleted_tasks_count += len(tasks_to_delete)
        filters = {
            "name": ("in", [t.name for t in tasks_to_delete]),
        }
        frappe.db.delete("Funnel Task", filters)
        frappe.db.commit()
        tasks_to_delete = get_deletable_funnel_tasks(statuses, cutoff_date_string)
    return deleted_tasks_count


@frappe.whitelist()
def clear_funnel_tasks():
    settings = frappe.get_single("ChatNext Settings")

    auto_clear_funnel_tasks = settings.auto_clear_funnel_tasks
    number_of_days_to_keep_completed_tasks = settings.number_of_days_to_keep_completed_tasks or 30
    number_of_days_to_keep_failed_tasks = settings.number_of_days_to_keep_failed_tasks or 60

    auto_clear_incomplete_funnel_task = settings.auto_clear_incomplete_funnel_task
    number_of_days_to_keep_pending__awaiting_task = settings.number_of_days_to_keep_pending__awaiting_task or 500

    if not auto_clear_funnel_tasks:
        return frappe._("Auto clear Funnel tasks is disabled. No action taken.")

    deleted_task_count = delete_funnel_tasks(
        ['cancelled', 'completed'],
        number_of_days_to_keep_completed_tasks
    )
    deleted_task_count += delete_funnel_tasks(
        ['failed'],
        number_of_days_to_keep_failed_tasks
    )

    if not auto_clear_incomplete_funnel_task:
        return frappe._(f"{deleted_task_count} Complete Funnel Task deleted")

    deleted_task_count += delete_funnel_tasks(
        ['pending', 'awaiting_trigger'],
        number_of_days_to_keep_pending__awaiting_task
    )

    return frappe._(f"{deleted_task_count} Funnel Task deleted")


def get_datetime_string(days):
    # Get the current date
    current_date = datetime.now().date()

    # Calculate the date n days ago
    date_n_days_ago = current_date - timedelta(days=days)

    # Format the date as a string
    datetime_string = date_n_days_ago.strftime('%Y-%m-%d 00:00:00')

    return datetime_string
