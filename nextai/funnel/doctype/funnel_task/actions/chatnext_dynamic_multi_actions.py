import json
import frappe
from nextai.funnel.doctype.funnel_task import task_states, action_return_keys
from nextai.funnel.doctype.funnel_task.utils.create_update_task import update_task_status
from nextai.funnel.doctype.funnel_task.utils.todo_utils import create_approval_todo
from nextai.funnel.doctype.funnel_task.actions.fetch_approval_matrix import fetch_approval_matrix


def chatnext_dynamic_multi_actions(action_node, variables):
    try:
        node_data = json.loads(action_node.data)
        result = fetch_approval_matrix(action_node, variables)
        matching_rules = result.get("matching_rules", [])

        if not matching_rules:
            raise ValueError("No matching approval rules found from matrix")

        matching_rule = matching_rules[0]
        matrix_name = matching_rule.get("name")
        if not matrix_name:
            raise ValueError("Approval Matrix is missing in matching rule")

        matrix_doc = frappe.get_doc("Approval Policy Matrix", matrix_name)
        approval_mode = matrix_doc.approval_mode or "Sequential"
        approval_stages = [stage.as_dict() for stage in matrix_doc.approval_stages]

        if not approval_stages:
            raise ValueError("No approval stages defined in the matrix")

        approval_tracker = frappe.get_doc({
            "doctype": "Approval Tracker",
            "status": "Pending",
            "doc_type": variables.get("doctype"),
            "doc_name": variables.get("docname"),
            "task": variables.get("task_name"),
            "approval_matrix": matrix_name,
            "current_approval_step": 0,
            "approval_mode": approval_mode,
            "approval_stages": approval_stages,
        }).insert(ignore_permissions=True)

        if approval_mode == "Sequential":
            first_stage = approval_stages[0]
            if not first_stage.get("user") and not first_stage.get("role"):
                raise ValueError("First approval stage must have user or role")
            log = approval_tracker.append("approval_logs", {
                "status": "Pending",
                "role": first_stage.get("role"),
                "user": first_stage.get("user"),
            })
            log.insert(ignore_permissions=True)
            create_approval_todo(approval_tracker.doctype,approval_tracker.name, log)

        elif approval_mode == "Parallel":
            for stage in approval_stages:
                if not stage.get("user") and not stage.get("role"):
                    raise ValueError("Each approval stage must have user or role")
                log = approval_tracker.append("approval_logs", {
                    "status": "Pending",
                    "role": stage.get("role"),
                    "user": stage.get("user"),
                })
                log.insert(ignore_permissions=True)
                create_approval_todo(approval_tracker.doctype,approval_tracker.name, log)

        else:
            raise ValueError(f"Unsupported approval mode: {approval_mode}")

        update_task_status(variables["task_name"], status=task_states.AWAITING_TRIGGER)

        return {
            action_return_keys.result: {
                "approval_tracker": approval_tracker.name
            },
            action_return_keys.skip_task_creation: True,
            action_return_keys.skip_task_update: True
        }

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "chatnext_dynamic_multi_actions")
        raise Exception(f"[Approval Tracker Node Error] {str(e)}")
