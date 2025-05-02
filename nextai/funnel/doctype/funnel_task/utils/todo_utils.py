import frappe
from frappe.utils import now_datetime


def create_approval_todo(reference_type, reference_name, log):
    frappe.logger("debug").debug(f"Creating ToDo for {reference_type} {reference_name} with log {log}")
    try:
        if not all([reference_type, reference_name, log]):
            raise ValueError("Missing required parameters: reference_type, reference_name, or log")

        # Prepare common ToDo fields
        todo_fields = {
            "doctype": "ToDo",
            "status": "Open",
            "reference_type": reference_type,
            "reference_name": reference_name,
            "assigned_by": frappe.session.user,
            "description": f"Approval required for {reference_type} {reference_name}",
            "date": now_datetime().date(),
        }

        # Assign ToDo to user or role
        if log.user:
            todo_fields["allocated_to"] = log.user
        elif log.role:
            todo_fields["role"] = log.role
        else:
            raise ValueError("Approval log missing both user and role")

        # Create the ToDo
        todo = frappe.get_doc(todo_fields)
        todo.insert(ignore_permissions=True)

        # Link the ToDo back to the log
        log.db_set("todo_reference", todo.name)

        return todo.name

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "create_approval_todo")
        raise Exception(f"[ToDo Creation Failed] {str(e)}")
