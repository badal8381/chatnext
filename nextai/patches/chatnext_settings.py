import frappe

default_settings = {
    'maximum_funnel_task_count': 100000,
    'keep_tasks_used_for_todo_in_days': 365,
    'auto_clear_funnel_tasks': True,
    'number_of_days_to_keep_completed_tasks': 30,
    'number_of_days_to_keep_failed_tasks': 60,
    'auto_clear_incomplete_funnel_task': True,
    'number_of_days_to_keep_pending__awaiting_task': 300,
    'keep_tasks_used_in_todo': True
}


def set_initial_settings_for_already_installed_sites():
    settings = frappe.get_single("ChatNext Settings")
    print(settings.as_dict())
    for key, value in default_settings.items():
        if not settings.get(key):
            settings.set(key, value)
    print(settings.as_dict())
    settings.save()


def execute():
    set_initial_settings_for_already_installed_sites()
