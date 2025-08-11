import frappe
from nextai.funnel.doctype.funnel_task.utils.create_update_task import update_task_status
from nextai.funnel.doctype.funnel_task import task_states
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import get_next_action_nodes
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task
from nextai.funnel.doctype.funnel_task.funnel_task import queue_execute_pending_tasks, set_funnel_user
from nextai.funnel.doctype.funnel_task.utils.todo_utils import create_approval_todo
from nextai.funnel.doctype.funnel_task.actions.chatnext_dynamic_multi_actions import (
    fetch_employee_from_doc,
    fetch_employee_from_linked_doc,
    fetch_reporting_manager_user
)
from frappe.core.doctype.communication.email import make as create_email

def action_select_handler(todo_doc, selected_action,user_id, variables=None):
    if variables is None:
        variables = {}
    action_to_status = {
        "approve": "Closed",
        "reject": "Cancelled"
    }
    status = action_to_status.get(selected_action.lower())
    if not status:
        frappe.throw(f"Invalid action selected: {selected_action}")
    todo = frappe.get_doc("ToDo", todo_doc.name)
    todo.status = status
    todo.save()
    process_approval_action(todo, user_id)

@frappe.whitelist()
def action_api_handler(todo_ids, selected_action, variables=None):
    user_id = frappe.session.user
    set_funnel_user()
    for todo_id in todo_ids:
        if todo_id:
            todo = frappe.get_doc("ToDo", todo_id)
            action_select_handler(todo, selected_action, user_id, variables)

    return {"status": "success", "message": "Bulk action processed successfully."}


def process_next_approval_stage(tracker):
    while tracker.current_approval_step < len(tracker.approval_stages):
        next_stage = tracker.approval_stages[tracker.current_approval_step]
        metrix_doc = frappe.get_doc("Approval Policy Matrix", tracker.approval_matrix)
        approver_type = next_stage.get("approver_type")
        update_field = next_stage.get("update_field")
        update_value = next_stage.get("update_value")
        email_template = next_stage.get("email_template")
        approval_timeline_in_days = next_stage.get("approval_timeline_in_days", 0)
        def send_approval_email(log):
            if not email_template:
                return

            template_doc = frappe.get_doc("Email Template", email_template)
            context = {
                "doc": frappe.get_doc(tracker.doc_type, tracker.doc_name),
                "tracker": tracker,
                "log": log
            }

            recipients = []

            if log.user:
                recipients.append(log.user)
            elif log.role:
                role_users = frappe.get_all("Has Role", filters={"role": log.role}, fields=["parent"])
                recipients = [r.parent for r in role_users if r.parent != "Administrator"]

            if recipients:
                create_email(
                    recipients=", ".join(recipients),
                    subject=frappe.render_template(template_doc.subject, context),
                    content=frappe.render_template(template_doc.response, context),
                    communication_medium="Email",
                    send_email=True
                )

        def create_pending_log(**kwargs):
            log = tracker.append("approval_logs", {
                "status": "Pending",
                "approver_type": approver_type,
                "update_field": update_field,
                "update_value": update_value,
                "approval_timeline_in_days": approval_timeline_in_days,
                **kwargs
            })
            log.insert(ignore_permissions=True)
            create_approval_todo(tracker.doctype, tracker.name, log)
            send_approval_email(log)
            return log

        if approver_type == "Level":
            employee = (
                fetch_employee_from_doc(tracker.doc_type, tracker.doc_name, metrix_doc.select_employee_field)
                if metrix_doc.parent_employee_link_field == "doc"
                else fetch_employee_from_linked_doc(
                    tracker.doc_type,
                    tracker.doc_name,
                    metrix_doc.select_employee_field,
                    metrix_doc.parent_employee_link_field
                )
            )
            if employee:
                user = fetch_reporting_manager_user(employee, next_stage.get("level"))
                if user:
                    create_pending_log(user=user, role=next_stage.get("role"))
                    return
        elif approver_type == "Role":
            create_pending_log(role=next_stage.get("role"))
            return
        elif approver_type == "User":
            user = next_stage.get("user")
            if user:
                create_pending_log(user=user)
                return
        elif approver_type == "Field":
            field_name = next_stage.get("user_field")
            field_doc = frappe.get_doc(tracker.doc_type, tracker.doc_name)
            user = field_doc.get(field_name)
            if user:
                create_pending_log(user=user)
                return
        # Handle skipped stage
        if tracker.allow_skip_missing_level:
            tracker.append("approval_logs", {
                "status": "Skipped",
                "role": None,
                "user": None,
                "approver_type": approver_type,
                "update_field": update_field,
                "update_value": update_value
            }).insert(ignore_permissions=True)
            tracker.current_approval_step += 1
            tracker.save()
            continue
        else:
            break

    # End of approval stages
    if tracker.current_approval_step >= len(tracker.approval_stages):
        tracker.status = "Approved"
        tracker.save()
        task = update_task_status(tracker.task, task_states.COMPLETED)
        next_action_nodes = get_next_action_nodes(task.target_node_id)
        for next_node in next_action_nodes:
            create_new_task(task.workflow, next_node.id, tracker.task, task.name)
        queue_execute_pending_tasks()

def process_approval_action(todo, user_id):
    if todo.status not in ["Closed", "Cancelled"]:
        return

    log_name = frappe.db.get_value("Approval Log Entry", {"todo_reference": todo.name}, "name")
    if not log_name:
        raise ValueError(f"Approval Log Entry not found for ToDo {todo.name}")

    approval_log = frappe.get_doc("Approval Log Entry", log_name)

    if approval_log.role and not approval_log.user:
        approval_log.user = user_id or frappe.session.user

    approval_log.status = "Approved" if todo.status == "Closed" else "Rejected"
    approval_log.approval_time = frappe.utils.now()

    # 🔽 If update_field and update_value are provided, update the target document
    if approval_log.update_field and approval_log.update_value and approval_log.status == "Approved":
        try:
            target_doc = frappe.get_doc(approval_log.parenttype, approval_log.parent)
            doc = frappe.get_doc(target_doc.doc_type, target_doc.doc_name)
            field = approval_log.update_field
            value = approval_log.update_value
            doc.set(field, value)
            doc.save(ignore_permissions=True)
        except Exception as e:
            frappe.log_error(frappe.get_traceback(), "Failed to update document field from approval log")
            frappe.throw(f"Failed to update field {field} in {doc.doctype}: {str(e)}")

    approval_log.save()
    approval_log.reload()

    tracker = frappe.get_doc("Approval Tracker", approval_log.parent)

    if approval_log.status == "Rejected":
        tracker.status = "Rejected"
        tracker.save()
        return

    # Sequential flow...
    if tracker.approval_mode == "Sequential":
        tracker.current_approval_step += 1
        if tracker.current_approval_step < len(tracker.approval_stages):
            tracker.save()
            process_next_approval_stage(tracker)
        else:
            tracker.status = "Approved"
            tracker.save()
            task = update_task_status(tracker.task, task_states.COMPLETED)
            next_action_nodes = get_next_action_nodes(task.target_node_id)
            for next_node in next_action_nodes:
                create_new_task(task.workflow, next_node.id, tracker.task, task.name)
            queue_execute_pending_tasks()

    # Parallel flow...
    elif tracker.approval_mode == "Parallel":
        if all(log.status == "Approved" for log in tracker.approval_logs):
            tracker.status = "Approved"
            tracker.save()
            task = update_task_status(tracker.task, task_states.COMPLETED)
            next_action_nodes = get_next_action_nodes(task.target_node_id)
            for next_node in next_action_nodes:
                create_new_task(task.workflow, next_node.id, tracker.task, task.name)
            queue_execute_pending_tasks()
