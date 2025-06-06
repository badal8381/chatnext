import frappe
from nextai.funnel.doctype.funnel_task import task_states
from nextai.funnel.doctype.funnel_task.actions.chatnext_dynamic_multi_actions import fetch_employee_from_doc, \
    fetch_employee_from_linked_doc, fetch_reporting_manager_user
from nextai.funnel.doctype.funnel_task.funnel_task import queue_execute_pending_tasks
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task
from nextai.funnel.doctype.funnel_task.utils.create_update_task import update_task_status
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import get_next_action_nodes
from nextai.funnel.doctype.funnel_task.utils.todo_utils import create_approval_todo


def action_select_handler(todo_doc, selected_action, user_id, variables=None):
    if variables is None:
        variables = {}
    print(selected_action, user_id, todo_doc.as_dict())
    # TODO: implement complete code


def todo_status_update_handler(todo, variables):
    if todo.status == "Closed":
        log_name = frappe.db.get_value("Approval Log Entry", {"todo_reference": todo.name}, "name")
        if not log_name:
            raise ValueError(f"Approval Log Entry not found for ToDo {todo.name}")
        approval_log = frappe.get_doc("Approval Log Entry", log_name)
        if approval_log.role and not approval_log.user:
            approval_log.user = frappe.session.user

        approval_log.status = "Approved"
        approval_log.approval_time = frappe.utils.now()
        approval_log.save()
        approval_log.reload()

        tracker_name = approval_log.parent
        tracker = frappe.get_doc("Approval Tracker", tracker_name)
        if tracker.approval_mode == "Sequential":
            totol_steps = len(tracker.approval_stages)
            tracker.current_approval_step += 1
            tracker.save()
            if totol_steps > len(tracker.approval_logs):
                next_stage = tracker.approval_stages[tracker.current_approval_step]
                approval_tracker = frappe.get_doc("Approval Tracker", tracker_name)
                metrix_doc = frappe.get_doc("Approval Policy Matrix", approval_tracker.approval_matrix)
                if next_stage.get("approver_type") == "Level":
                    level = next_stage.get("level")
                    employee = fetch_employee_from_doc(approval_tracker.doc_type, approval_tracker.doc_name,
                                                       metrix_doc.select_employee_field) if metrix_doc.parent_employee_link_field == "doc" else fetch_employee_from_linked_doc(
                        approval_tracker.doc_type, approval_tracker.doc_name, metrix_doc.select_employee_field,
                        metrix_doc.parent_employee_link_field)
                    if employee:
                        reporting_manager_user_id = fetch_reporting_manager_user(employee, level)
                        if reporting_manager_user_id:
                            log = approval_tracker.append("approval_logs", {
                                "status": "Pending",
                                "role": next_stage.get("role"),
                                "approver_type": next_stage.get("approver_type"),
                                "user": reporting_manager_user_id,
                            })
                            log.insert(ignore_permissions=True)
                            create_approval_todo(approval_tracker.doctype, approval_tracker.name, log)

                elif next_stage.get("approver_type") == "Role":
                    # Handle Role-based approval
                    log = approval_tracker.append("approval_logs", {
                        "status": "Pending",
                        "role": next_stage.get("role"),
                        "approver_type": next_stage.get("approver_type"),
                    })
                    log.insert(ignore_permissions=True)
                    create_approval_todo(approval_tracker.doctype, approval_tracker.name, log)

                elif next_stage.get("approver_type") == "User":
                    # Handle User-based approval
                    log = approval_tracker.append("approval_logs", {
                        "status": "Pending",
                        "user": next_stage.get("user"),
                        "approver_type": next_stage.get("approver_type"),
                    })
                    log.insert(ignore_permissions=True)
                    create_approval_todo(approval_tracker.doctype, approval_tracker.name, log)
                elif next_stage.get("approver_type") == "Field":
                    # Handle Field-based approval
                    field_name = next_stage.get("user_field")
                    field_doc = frappe.get_doc(approval_tracker.doc_type, approval_tracker.doc_name)
                    field_value = field_doc.get(field_name)
                    if field_value:
                        log = approval_tracker.append("approval_logs", {
                            "status": "Pending",
                            "user": field_value,
                            "approver_type": next_stage.get("approver_type"),
                        })
                        log.insert(ignore_permissions=True)
                        create_approval_todo(approval_tracker.doctype, approval_tracker.name, log)
            else:
                tracker.status = "Approved"
                tracker.save()

                task = update_task_status(tracker.task, task_states.COMPLETED)
                next_action_nodes = get_next_action_nodes(task.target_node_id)
                for next_node in next_action_nodes:
                    create_new_task(task.workflow, next_node.id, tracker.task, task.name)
                queue_execute_pending_tasks()

        elif tracker.approval_mode == "Parallel":
            if all(log.status == "Approved" for log in tracker.approval_logs):
                tracker.status = "Approved"
                tracker.save()

                task = update_task_status(tracker.task, task_states.COMPLETED)
                next_action_nodes = get_next_action_nodes(task.target_node_id)
                for next_node in next_action_nodes:
                    create_new_task(task.workflow, next_node.id, tracker.task, task.name)
                queue_execute_pending_tasks()
