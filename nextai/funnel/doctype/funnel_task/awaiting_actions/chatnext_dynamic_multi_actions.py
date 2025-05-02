import frappe
from nextai.funnel.doctype.funnel_task.utils.create_update_task import update_task_status
from nextai.funnel.doctype.funnel_task import task_states
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import get_next_action_nodes
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task
from nextai.funnel.doctype.funnel_task.funnel_task import queue_execute_pending_tasks
from nextai.funnel.doctype.funnel_task.utils.todo_utils import create_approval_todo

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
                log = tracker.append("approval_logs", {
                    "status": "Pending",
                    "role": next_stage.get("role"),
                    "user": next_stage.get("user"),
                })
                log.insert(ignore_permissions=True)
                create_approval_todo(tracker.doc_type, tracker.doc_name, log)
            else:
                tracker.status = "Approved"
                tracker.save()

                task=update_task_status(tracker.task, task_states.COMPLETED)
                next_action_nodes = get_next_action_nodes(task.target_node_id)
                for next_node in next_action_nodes:
                    create_new_task(task.workflow, next_node.id, tracker.task, task.name)
                queue_execute_pending_tasks()

        elif tracker.approval_mode == "Parallel":
            if all(log.status == "Approved" for log in tracker.approval_logs):
                tracker.status = "Approved"
                tracker.save()

                task=update_task_status(tracker.task, task_states.COMPLETED)
                next_action_nodes = get_next_action_nodes(task.target_node_id)
                for next_node in next_action_nodes:
                    create_new_task(task.workflow, next_node.id, tracker.task, task.name)
                queue_execute_pending_tasks()
