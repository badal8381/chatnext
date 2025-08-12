# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt
from datetime import datetime, timedelta

import frappe
from frappe.model.document import Document
from nextai.core_handshake import connect_user_to_core


class ChatNextSettings(Document):

    def on_update(self):
        funnel_user_roles = frappe.get_roles(self.funnel_user)
        if 'System Manager' not in funnel_user_roles:
            frappe.msgprint('Selected Funnel User is not System Manager. Funnel may not work as expected.')
        try:
            funnel_user_doc = frappe.get_doc('User', self.funnel_user)
            if not funnel_user_doc.chatnext_api_key or not funnel_user_doc.chatnext_api_secret:
                connect_user_to_core(self.funnel_user)
        except:
            funnel_user_doc = frappe.get_doc('User', self.funnel_user)
            funnel_user_doc.chatnext_api_key = funnel_user_doc.chatnext_api_key or "api_key"
            funnel_user_doc.chatnext_api_secret = funnel_user_doc.chatnext_api_secret or "api_secret"
            funnel_user_doc.save(ignore_permissions=True)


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


# ----------------------- #
# delete the funnel tasks #
# ----------------------- #

def get_datetime_string_before(days):
    current_date = datetime.now()
    date_n_days_ago = current_date - timedelta(days=days)
    datetime_string = date_n_days_ago.strftime('%Y-%m-%d %H:%M:%S')
    return datetime_string


def get_non_deletable_funnel_tasks(max_days=None):
    # get tasks used in To-Do for actions in last max_days, (all if max_days is None)
    tasks_used_for_todo = frappe.db.sql(
        '''
            select custom_funnel_task from `tabToDo` where custom_funnel_task is not null and custom_funnel_task != '' and status = 'Open' and modified > %(modified_after)s
        ''', values={
            'modified_after': get_datetime_string_before(max_days)
        }, as_dict=True
    ) if max_days else frappe.db.sql(
        '''
            select custom_funnel_task from `tabToDo` where custom_funnel_task is not null and custom_funnel_task != '' and status = 'Open'
        ''', as_dict=True
    )
    return [t.custom_funnel_task for t in tasks_used_for_todo]


def get_last_layer_of_funnel_tasks(statuses: list[str], modified_before):
    return frappe.db.sql(
        '''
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
        }, as_dict=True
    )


def delete_funnel_tasks_by_layer(statuses: list[str], days_interval):
    cutoff_date = datetime.today() - timedelta(days=days_interval)
    cutoff_date_string = cutoff_date.strftime("%Y-%m-%d %H:%M:%S")

    deleted_tasks_count = 0
    tasks_to_delete = get_last_layer_of_funnel_tasks(statuses, cutoff_date_string)
    while tasks_to_delete:
        filters = {
            "name": ("in", [t.name for t in tasks_to_delete]),
        }
        frappe.db.delete("Funnel Task", filters)
        frappe.db.commit()
        deleted_tasks_count += len(tasks_to_delete)
        tasks_to_delete = get_last_layer_of_funnel_tasks(statuses, cutoff_date_string)
    return deleted_tasks_count


def get_oldest_funnel_task_time():
    return frappe.db.sql(
        '''
           select min(modified) as task_time from `tabFunnel Task`
       ''', values={}, as_dict=True
    )


def delete_all_types_of_funnel_tasks(cutoff_date, excluded_funnel_tasks):
    cutoff_date_string = cutoff_date.strftime("%Y-%m-%d %H:%M:%S")
    filters = {
        "modified": ("<", cutoff_date_string),
        "name": ("not in", excluded_funnel_tasks)
    }
    frappe.db.delete("Funnel Task", filters)
    frappe.db.commit()


def delete_all_types_of_funnel_tasks_in_interval(days_interval, keep_todo_tasks):
    cutoff_date_from_interval = datetime.today() - timedelta(days=days_interval)
    first_task_date = get_oldest_funnel_task_time()[0].task_time
    if not first_task_date: return
    non_deletable_funnel_tasks = get_non_deletable_funnel_tasks() if keep_todo_tasks else []

    delta_days = 1
    # keep deleting for day by day to keep the process light
    next_cutoff_date = first_task_date + timedelta(days=delta_days)
    while next_cutoff_date < cutoff_date_from_interval:
        delete_all_types_of_funnel_tasks(next_cutoff_date, non_deletable_funnel_tasks)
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
    return frappe.db.sql(
        '''
            select count(*) as task_count from `tabFunnel Task`
        ''', values={}, as_dict=True
    )


def delete_records_when_exceed_limit(limit, todo_tasks_day_limit):
    funnel_task_count = get_funnel_task_count()[0].task_count
    non_deletable_funnel_tasks = get_non_deletable_funnel_tasks(todo_tasks_day_limit)

    delete_count = 1000
    while funnel_task_count > limit + delete_count:
        frappe.db.sql(
            f'''
               DELETE FROM `tabFunnel Task` 
               where name not in %(non_deletable_funnel_tasks)s
               order by modified limit {delete_count};
           ''', values={
                'non_deletable_funnel_tasks': non_deletable_funnel_tasks
            }, as_dict=True
        )
        frappe.db.commit()
        new_funnel_task_count = get_funnel_task_count()[0].task_count
        if new_funnel_task_count == funnel_task_count:
            # nothing deleted
            break
        funnel_task_count = new_funnel_task_count


@frappe.whitelist()
def clear_funnel_tasks():
    settings = frappe.get_single("ChatNext Settings")

    maximum_funnel_task_count = settings.maximum_funnel_task_count or 100000
    keep_tasks_used_for_todo_in_days = settings.keep_tasks_used_for_todo_in_days or 365
    delete_records_when_exceed_limit(maximum_funnel_task_count, keep_tasks_used_for_todo_in_days)

    auto_clear_funnel_tasks = settings.auto_clear_funnel_tasks
    number_of_days_to_keep_completed_tasks = settings.number_of_days_to_keep_completed_tasks or 30
    number_of_days_to_keep_failed_tasks = settings.number_of_days_to_keep_failed_tasks or 60

    auto_clear_incomplete_funnel_task = settings.auto_clear_incomplete_funnel_task
    number_of_days_to_keep_pending__awaiting_task = settings.number_of_days_to_keep_pending__awaiting_task or 300
    keep_tasks_used_in_todo = settings.keep_tasks_used_in_todo

    if auto_clear_funnel_tasks and auto_clear_incomplete_funnel_task:
        # all tasks till max days can be deleted
        max_no_of_days = max(
            number_of_days_to_keep_failed_tasks,
            number_of_days_to_keep_completed_tasks,
            number_of_days_to_keep_pending__awaiting_task
        )
        delete_all_types_of_funnel_tasks_in_interval(max_no_of_days, keep_tasks_used_in_todo)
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
