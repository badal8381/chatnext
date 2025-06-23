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
        allow_skip = matrix_doc.allow_skip_missing_level or 0
        restart_from_rejection = matrix_doc.restart_from_rejection_point or 0

        approval_stages = [stage.as_dict() for stage in matrix_doc.approval_stages]
        if not approval_stages:
            raise ValueError("No approval stages defined in the matrix")

        # Check for previously rejected tracker
        if restart_from_rejection:
            previous_rejected_tracker = frappe.get_all("Approval Tracker", filters={
                "doc_type": variables.get("doctype"),
                "doc_name": variables.get("docname"),
                "approval_matrix": matrix_name,
                "status": "Rejected",
                "restart_from_rejection_point": 1
            }, order_by="creation desc", limit=1)

            if previous_rejected_tracker:
                tracker_doc = frappe.get_doc("Approval Tracker", previous_rejected_tracker[0].name)
                rejected_log = next((log for log in tracker_doc.approval_logs if log.status == "Rejected"), None)
                if rejected_log:
                    # Reopen the ToDo for the rejected approver
                    rejected_log.status = "Pending"
                    rejected_log.approval_time = None
                    rejected_log.save()
                    create_approval_todo(tracker_doc.doctype, tracker_doc.name, rejected_log)

                    update_task_status(variables["task_name"], status=task_states.AWAITING_TRIGGER)
                    tracker_doc.status= "Pending"
                    tracker_doc.save(ignore_permissions=True)

                    return {
                        action_return_keys.result: {"approval_tracker": tracker_doc.name},
                        action_return_keys.skip_task_creation: True,
                        action_return_keys.skip_task_update: True
                    }

        # Create new tracker if no restart condition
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
            "allow_skip_missing_level": allow_skip,
            "restart_from_rejection_point": restart_from_rejection
        }).insert(ignore_permissions=True)

        doc = frappe.get_doc(variables.get("doctype"), variables.get("docname"))

        def add_log_or_skip(stage, user=None, role=None):
            approver_type = stage.get("approver_type")
            update_field= stage.get("update_field")
            update_value = stage.get("update_value")
            if not user and not role:
                if allow_skip:
                    approval_tracker.append("approval_logs", {
                        "status": "Skipped",
                        "role": None,
                        "user": None,
                        "approver_type": approver_type,
                        "update_field": update_field,
                        "update_value": update_value
                    })
                    return False
                else:
                    raise ValueError(f"Approver not found and skipping not allowed for stage: {stage}")
            log = approval_tracker.append("approval_logs", {
                "status": "Pending",
                "role": role,
                "user": user,
                "approver_type": approver_type,
                "update_field": update_field,
                "update_value": update_value
            })
            log.insert(ignore_permissions=True)
            create_approval_todo(approval_tracker.doctype, approval_tracker.name, log)
            return True

        def resolve_stage(stage):
            approver_type = stage.get("approver_type")
            if approver_type == "Level":
                level = stage.get("level")
                employee = (
                    fetch_employee_from_doc(variables.get("doctype"), variables.get("docname"), matrix_doc.select_employee_field)
                    if matrix_doc.parent_employee_link_field == "doc"
                    else fetch_employee_from_linked_doc(
                        variables.get("doctype"), variables.get("docname"),
                        matrix_doc.select_employee_field, matrix_doc.parent_employee_link_field
                    )
                )
                user_id = fetch_reporting_manager_user(employee, level) if employee else None
                return add_log_or_skip(stage, user=user_id, role=stage.get("role"))

            elif approver_type == "User":
                user = stage.get("user")
                return add_log_or_skip(stage, user=user if frappe.db.exists("User", user) else None)

            elif approver_type == "Role":
                role = stage.get("role")
                role_users = frappe.get_all("Has Role", filters={"role": role}, fields=["parent"])
                return add_log_or_skip(stage, role=role if role_users else None)

            elif approver_type == "Field":
                user = doc.get(stage.get("user_field"))
                return add_log_or_skip(stage, user=user if frappe.db.exists("User", user) else None)

            return add_log_or_skip(stage)

        if approval_mode == "Sequential":
            for index, stage in enumerate(approval_stages):
                if resolve_stage(stage):
                    approval_tracker.current_approval_step = index
                    approval_tracker.save(ignore_permissions=True)
                    break
            else:
                approval_tracker.status = "Approved"
                approval_tracker.save(ignore_permissions=True)
        elif approval_mode == "Parallel":
            for stage in approval_stages:
                resolve_stage(stage)
        else:
            raise ValueError(f"Unsupported approval mode: {approval_mode}")

        update_task_status(variables["task_name"], status=task_states.AWAITING_TRIGGER)

        return {
            action_return_keys.result: {"approval_tracker": approval_tracker.name},
            action_return_keys.skip_task_creation: True,
            action_return_keys.skip_task_update: True
        }

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "chatnext_dynamic_multi_actions")
        raise Exception(f"[Approval Tracker Node Error] {str(e)}")

# ---------------------- Helper Functions ----------------------

def fetch_employee_from_doc(doctype, docname, field_name):
    try:
        doc = frappe.get_doc(doctype, docname)
        actual_field_name = field_name.split(" (")[0]
        return doc.get(actual_field_name)
    except Exception:
        return None


def fetch_employee_from_linked_doc(doctype, docname, field_name, linked_field_name):
    try:
        doc = frappe.get_doc(doctype, docname)
        actual_field_name = field_name.split(" (")[0]
        meta = frappe.get_meta(doctype)
        linked_field_meta = next((f for f in meta.fields if f.fieldname == linked_field_name), None)
        if not linked_field_meta:
            return None
        linked_doctype = linked_field_meta.options
        linked_docname = doc.get(linked_field_name)
        if not linked_docname:
            return None
        linked_doc = frappe.get_doc(linked_doctype, linked_docname)
        return linked_doc.get(actual_field_name)
    except Exception:
        return None


def fetch_reporting_manager_user(employee_id, level):
    try:
        employee_doc = frappe.get_doc("Employee", employee_id)
        manager_id = employee_doc.reports_to
        if not manager_id:
            return None
        manager_doc = frappe.get_doc("Employee", manager_id)
        if level == "L1":
            return manager_doc.user_id
        if level == "L2":
            return fetch_reporting_manager_user(manager_id, "L1")
        if level == "L3":
            return fetch_reporting_manager_user(manager_id, "L2")
        if level == "L4":
            return fetch_reporting_manager_user(manager_id, "L3")
        if level == "L5":
            return fetch_reporting_manager_user(manager_id, "L4")
        return None
    except Exception:
        return None
