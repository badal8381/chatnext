"""
DEPRECATED: This module has been migrated to cn_todo_manager app.

All ToDo-related functionality has been moved to:
cn_todo_manager.chatnext_todo_manager.api

The functions in this file are kept for backward compatibility only
and will be removed in a future version.

Migration Date: 2025-09-23
"""

import warnings
import frappe
from frappe import _


def _deprecated_warning(func_name):
    """Show deprecation warning for migrated functions."""
    warnings.warn(
        f"nextai.todo.{func_name} is deprecated and has been moved to "
        f"cn_todo_manager.chatnext_todo_manager.api. "
        f"Please update your code to use the new module.",
        DeprecationWarning,
        stacklevel=3
    )
    frappe.log_error(
        f"Deprecated function called: nextai.todo.{func_name}. "
        f"This function has been migrated to cn_todo_manager.",
        "TODO Migration Warning"
    )


# Deprecated function stubs that redirect to new location
def create_repeat_event(self, method):
    """DEPRECATED: Moved to cn_todo_manager.chatnext_todo_manager.api.todo_recurrence"""
    _deprecated_warning("create_repeat_event")
    from cn_todo_manager.chatnext_todo_manager.api.todo_recurrence import create_repeat_event as new_func
    return new_func(self, method)


def set_task_list(self, method):
    """DEPRECATED: Moved to cn_todo_manager.chatnext_todo_manager.api.todo_utils"""
    _deprecated_warning("set_task_list")
    from cn_todo_manager.chatnext_todo_manager.api.todo_utils import set_task_list as new_func
    return new_func(self, method)


def calculate_unit(self, method):
    """DEPRECATED: Moved to cn_todo_manager.chatnext_todo_manager.api.todo_reminders"""
    _deprecated_warning("calculate_unit")
    from cn_todo_manager.chatnext_todo_manager.api.todo_reminders import calculate_unit as new_func
    return new_func(self, method)


@frappe.whitelist()
def get_todo_list(*args, **kwargs):
    """DEPRECATED: Moved to cn_todo_manager.chatnext_todo_manager.api.todo_api"""
    _deprecated_warning("get_todo_list")
    from cn_todo_manager.chatnext_todo_manager.api.todo_api import get_todo_list as new_func
    return new_func(*args, **kwargs)


@frappe.whitelist()
def get_team_members(user=None):
    """DEPRECATED: Moved to cn_todo_manager.chatnext_todo_manager.api.todo_api"""
    _deprecated_warning("get_team_members")
    from cn_todo_manager.chatnext_todo_manager.api.todo_api import get_team_members as new_func
    return new_func(user)


@frappe.whitelist()
def show_team_todos(user):
    """DEPRECATED: Moved to cn_todo_manager.chatnext_todo_manager.api.todo_api"""
    _deprecated_warning("show_team_todos")
    from cn_todo_manager.chatnext_todo_manager.api.todo_api import show_team_todos as new_func
    return new_func(user)


@frappe.whitelist()
def get_todo_categories(type=None):
    """DEPRECATED: Moved to cn_todo_manager.chatnext_todo_manager.api.todo_api"""
    _deprecated_warning("get_todo_categories")
    from cn_todo_manager.chatnext_todo_manager.api.todo_api import get_todo_categories as new_func
    return new_func(type)