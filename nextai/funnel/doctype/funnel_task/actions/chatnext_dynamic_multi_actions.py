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
            "allow_skip_missing_level": allow_skip
        }).insert(ignore_permissions=True)

        doc = frappe.get_doc(variables.get("doctype"), variables.get("docname"))

        def add_log_or_skip(stage, user=None, role=None):
            approver_type = stage.get("approver_type")

            if not user and not role:
                if allow_skip:
                    approval_tracker.append("approval_logs", {
                        "status": "Skipped",
                        "role": None,
                        "user": None,
                        "approver_type": approver_type
                    })
                    frappe.logger("debug").info(f"[SKIPPED] Missing approver for stage: {stage}")
                    return False
                else:
                    raise ValueError(f"Approver not found and skipping not allowed for stage: {stage}")

            log = approval_tracker.append("approval_logs", {
                "status": "Pending",
                "role": role,
                "user": user,
                "approver_type": approver_type
            })
            log.insert(ignore_permissions=True)
            create_approval_todo(approval_tracker.doctype, approval_tracker.name, log)
            return True

        def resolve_stage(stage):
            approver_type = stage.get("approver_type")
            frappe.logger("debug").info(f"[APPROVAL TRACKER] Resolving stage: {stage} ({approver_type})")

            if approver_type == "Level":
                level = stage.get("level")
                select_employee_field = matrix_doc.select_employee_field
                parent_employee_link_field = matrix_doc.parent_employee_link_field

                employee = (
                    fetch_employee_from_doc(variables.get("doctype"), variables.get("docname"), select_employee_field)
                    if parent_employee_link_field == "doc"
                    else fetch_employee_from_linked_doc(
                        variables.get("doctype"), variables.get("docname"),
                        select_employee_field, parent_employee_link_field
                    )
                )
                user_id = fetch_reporting_manager_user(employee, level) if employee else None
                return add_log_or_skip(stage, user=user_id, role=stage.get("role"))

            elif approver_type == "User":
                user = stage.get("user")
                user_exists = frappe.db.exists("User", user)
                return add_log_or_skip(stage, user=user if user_exists else None)

            elif approver_type == "Role":
                role = stage.get("role")
                role_users = frappe.get_all("Has Role", filters={"role": role}, fields=["parent"])
                return add_log_or_skip(stage, role=role if role_users else None)

            elif approver_type == "Field":
                field_name = stage.get("user_field")
                field_value = doc.get(field_name)
                user_exists = frappe.db.exists("User", field_value)
                return add_log_or_skip(stage, user=field_value if user_exists else None)

        # ✅ Sequential mode - Find the first valid approver
        if approval_mode == "Sequential":
            for index, stage in enumerate(approval_stages):
                success = resolve_stage(stage)
                if success:
                    approval_tracker.current_approval_step = index
                    approval_tracker.save(ignore_permissions=True)
                    break  # stop at the first valid approver
            else:
                # All were skipped
                frappe.logger("debug").info(f"[APPROVAL TRACKER] All stages skipped for {approval_tracker.name}")
                approval_tracker.status = "Approved"
                approval_tracker.save(ignore_permissions=True)

        # ✅ Parallel mode - Trigger all valid approvers
        elif approval_mode == "Parallel":
            for stage in approval_stages:
                resolve_stage(stage)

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
        linked_doctype = None
        if linked_field_name:
            meta = frappe.get_meta(doctype)
            field_meta = next((field for field in meta.fields if field.fieldname == linked_field_name), None)
            if field_meta and field_meta.fieldtype == "Link":
                linked_doctype = field_meta.options
        if not linked_doctype:
            return None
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
        reporting_manager_id = employee_doc.reports_to
        if not reporting_manager_id:
            return None
        reporting_manager = frappe.get_doc("Employee", reporting_manager_id)

        if level == "L1":
            return reporting_manager.user_id
        elif level == "L2":
            return fetch_reporting_manager_user(reporting_manager_id, "L1")
        elif level == "L3":
            return fetch_reporting_manager_user(reporting_manager_id, "L2")
        elif level == "L4":
            return fetch_reporting_manager_user(reporting_manager_id, "L3")
        elif level == "L5":
            return fetch_reporting_manager_user(reporting_manager_id, "L4")
        else:
            return None
    except Exception:
        return None
