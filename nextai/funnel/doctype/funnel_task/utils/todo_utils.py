import frappe
from frappe.utils import now_datetime


def create_approval_todo(reference_type, reference_name, log):
    try:
        if not all([reference_type, reference_name, log]):
            raise ValueError("Missing required parameters: reference_type, reference_name, or log")
        reference_doc = frappe.get_doc(reference_type, reference_name)
        # Prepare common ToDo fields
        todo_fields = {
            "doctype": "ToDo",
            "status": "Open",
            "reference_type": reference_doc.doc_type,
            "reference_name": reference_doc.doc_name,
            "custom_doctype_actions": "[\"Approve\", \"Reject\"]",
            "custom_funnel_task":reference_doc.task,
            "custom_approval_type": "Approval Matrix",
            "assigned_by": frappe.session.user,
            "description": f"Approval required for {reference_type} {reference_name}",
            "date": now_datetime().date(),
        }

        # Assign ToDo to user or role
        if log.user:
            todo_fields["allocated_to"] = log.user
            target_users = [log.user]

        elif log.role:
            todo_fields["role"] = log.role
            user_roles = frappe.get_all(
                "Has Role",
                filters={"role": log.role, "parenttype": "user"},
                fields=["parent"],
            )
            target_users = [ur.parent for ur in user_roles]

        else:
            raise ValueError("Approval log missing both user and role")
        
        user_id = frappe.session.user
        frappe.session.user = 'Administrator'
        for _target_user in target_users:
            already_shared = frappe.db.exists("DocShare", {
                "user": _target_user,
                "share_doctype": reference_doc.doc_type,
                "share_name": reference_doc.doc_name
            })

            if not already_shared:
                share_doc = frappe.new_doc("DocShare")
                share_doc.user = _target_user
                share_doc.share_doctype = reference_doc.doc_type
                share_doc.share_name = reference_doc.doc_name
                share_doc.read = 1
                share_doc.save(ignore_permissions=True)

        # Restore session user
        frappe.session.user = user_id


        # Create the ToDo
        todo = frappe.get_doc(todo_fields)
        todo.insert(ignore_permissions=True)

        # Link the ToDo back to the log
        log.db_set("todo_reference", todo.name)

        return todo.name

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "create_approval_todo")
        raise Exception(f"[ToDo Creation Failed] {str(e)}")
