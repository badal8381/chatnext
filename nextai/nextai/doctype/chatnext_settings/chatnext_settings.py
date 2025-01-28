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


def get_datetime_string(days):
    # Get the current date
    current_date = datetime.now().date()

    # Calculate the date n days ago
    date_n_days_ago = current_date - timedelta(days=days)

    # Format the date as a string
    datetime_string = date_n_days_ago.strftime('%Y-%m-%d 00:00:00')

    return datetime_string


# ----------------------- #
# delete the funnel tasks #
# ----------------------- #

def get_last_layer_of_funnel_tasks(statuses: list[str], modified_before):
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


def delete_funnel_tasks_by_layer(statuses: list[str], days_interval):
    cutoff_date = datetime.today() - timedelta(days=days_interval)
    cutoff_date_string = cutoff_date.strftime("%Y-%m-%d %H:%M:%S")

    deleted_tasks_count = 0
    tasks_to_delete = get_last_layer_of_funnel_tasks(statuses, cutoff_date_string)
    while tasks_to_delete:
        deleted_tasks_count += len(tasks_to_delete)
        filters = {
            "name": ("in", [t.name for t in tasks_to_delete]),
        }
        frappe.db.delete("Funnel Task", filters)
        frappe.db.commit()
        tasks_to_delete = get_last_layer_of_funnel_tasks(statuses, cutoff_date_string)
    return deleted_tasks_count


def get_oldest_funnel_task_time():
    return frappe.db.sql('''
           select min(modified) as task_time from `tabFunnel Task`
       ''', values={}, as_dict=True)


def delete_all_types_of_funnel_tasks(cutoff_date):
    cutoff_date_string = cutoff_date.strftime("%Y-%m-%d %H:%M:%S")
    filters = {
        "modified": ("<", cutoff_date_string),
    }
    frappe.db.delete("Funnel Task", filters)
    frappe.db.commit()


def delete_all_types_of_funnel_tasks_in_interval(days_interval):
    cutoff_date_from_interval = datetime.today() - timedelta(days=days_interval)
    first_task_date = get_oldest_funnel_task_time()[0].task_time

    delta_days = 1
    next_cutoff_date = first_task_date + timedelta(days=delta_days)
    while next_cutoff_date < cutoff_date_from_interval:
        delete_all_types_of_funnel_tasks(next_cutoff_date)
        next_cutoff_date = next_cutoff_date + timedelta(days=delta_days)


def delete_finished_funnel_workflows(days_interval):
    cutoff_date = datetime.today() - timedelta(days=days_interval)
    cutoff_date_string = cutoff_date.strftime("%Y-%m-%d %H:%M:%S")
    filters = {
        "modified": ("<", cutoff_date_string),
        "status": ("=", "finished")
    }
    frappe.db.delete("Funnel Workflow", filters)
    frappe.db.commit()


def get_funnel_task_count():
    return frappe.db.sql('''
           select count(*) as task_count from `tabFunnel Task`
       ''', values={}, as_dict=True)


def delete_records_when_exceed_limit(limit):
    funnel_task_count = get_funnel_task_count()[0].task_count

    delete_count = 1000
    remaining = funnel_task_count - delete_count
    while remaining > limit:
        frappe.db.sql(f'''
           DELETE FROM `tabFunnel Task` order by modified limit {delete_count};
       ''', values={}, as_dict=True)
        frappe.db.commit()
        remaining -= delete_count


@frappe.whitelist()
def clear_funnel_tasks():
    settings = frappe.get_single("ChatNext Settings")

    maximum_funnel_task_count = settings.maximum_funnel_task_count or 100000
    delete_records_when_exceed_limit(maximum_funnel_task_count)

    auto_clear_funnel_tasks = settings.auto_clear_funnel_tasks
    number_of_days_to_keep_completed_tasks = settings.number_of_days_to_keep_completed_tasks or 30
    number_of_days_to_keep_failed_tasks = settings.number_of_days_to_keep_failed_tasks or 60

    auto_clear_incomplete_funnel_task = settings.auto_clear_incomplete_funnel_task
    number_of_days_to_keep_pending__awaiting_task = settings.number_of_days_to_keep_pending__awaiting_task or 300

    if auto_clear_funnel_tasks and auto_clear_incomplete_funnel_task:
        # all tasks till max days can be deleted
        max_no_of_days = max(
            number_of_days_to_keep_failed_tasks,
            number_of_days_to_keep_completed_tasks,
            number_of_days_to_keep_pending__awaiting_task
        )
        delete_all_types_of_funnel_tasks_in_interval(max_no_of_days)
        delete_finished_funnel_workflows(max_no_of_days)

        if number_of_days_to_keep_completed_tasks == number_of_days_to_keep_failed_tasks and \
                number_of_days_to_keep_failed_tasks == number_of_days_to_keep_pending__awaiting_task:
            # when all equal there would not be anything remaining to delete
            return frappe._(f"Funnel Task deleted upto last {number_of_days_to_keep_completed_tasks} days")

    if not auto_clear_funnel_tasks:
        return frappe._("Auto clear Funnel tasks is disabled. No action taken.")

    deleted_task_count = delete_funnel_tasks_by_layer(
        ['cancelled', 'completed'],
        number_of_days_to_keep_completed_tasks
    )
    deleted_task_count += delete_funnel_tasks_by_layer(
        ['failed'],
        number_of_days_to_keep_failed_tasks
    )

    if not auto_clear_incomplete_funnel_task:
        return frappe._(f"{deleted_task_count} Complete Funnel Task deleted")

    deleted_task_count += delete_funnel_tasks_by_layer(
        ['pending', 'awaiting_trigger'],
        number_of_days_to_keep_pending__awaiting_task
    )
    return frappe._(f"{deleted_task_count} Funnel Task deleted")
