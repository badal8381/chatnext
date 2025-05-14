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

        # Handle Sequential approval mode
        if approval_mode == "Sequential":
            # for stage in approval_stages:
            stage = approval_stages[0]
            if stage.get("approver_type") == "Level":
                level = stage.get("level")
                select_employee_field = matrix_doc.select_employee_field
                parent_employee_link_field = matrix_doc.parent_employee_link_field
                employee = fetch_employee_from_doc(variables.get("doctype"), variables.get("docname"), select_employee_field) if parent_employee_link_field == "doc" else fetch_employee_from_linked_doc(variables.get("doctype"), variables.get("docname"), select_employee_field, parent_employee_link_field)
                if employee:
                    reporting_manager_user_id = fetch_reporting_manager_user(employee, level)
                    if reporting_manager_user_id:
                        log = approval_tracker.append("approval_logs", {
                            "status": "Pending",
                            "role": stage.get("role"),
                            "approver_type":stage.get("approver_type"),
                            "user": reporting_manager_user_id,
                        })
                        log.insert(ignore_permissions=True)
                        create_approval_todo(approval_tracker.doctype, approval_tracker.name, log)

            elif stage.get("approver_type") == "Role":
                # Handle Role-based approval
                log = approval_tracker.append("approval_logs", {
                    "status": "Pending",
                    "role": stage.get("role"),
                    "approver_type":stage.get("approver_type"),
                })
                log.insert(ignore_permissions=True)
                create_approval_todo(approval_tracker.doctype, approval_tracker.name, log)

            elif stage.get("approver_type") == "User":
                # Handle User-based approval
                log = approval_tracker.append("approval_logs", {
                    "status": "Pending",
                    "user": stage.get("user"),
                    "approver_type":stage.get("approver_type"),
                })
                log.insert(ignore_permissions=True)
                create_approval_todo(approval_tracker.doctype, approval_tracker.name, log)
            elif stage.get("approver_type") == "Field":
                # Handle Field-based approval
                field_name = stage.get("user_field")
                field_doc = frappe.get_doc(variables.get("doctype"), variables.get("docname"))
                field_value = field_doc.get(field_name)
                if field_value:
                    log = approval_tracker.append("approval_logs", {
                        "status": "Pending",
                        "user": field_value,
                        "approver_type":stage.get("approver_type"),
                    })
                    log.insert(ignore_permissions=True)
                    create_approval_todo(approval_tracker.doctype, approval_tracker.name, log)


        # Handle Parallel approval mode
        elif approval_mode == "Parallel":
            for stage in approval_stages:
                if stage.get("approver_type") == "Level":
                    level = stage.get("level")
                    select_employee_field = matrix_doc.select_employee_field
                    parent_employee_link_field = matrix_doc.parent_employee_link_field
                    employee = fetch_employee_from_doc(variables.get("doctype"), variables.get("docname"), select_employee_field) if parent_employee_link_field == "doc" else fetch_employee_from_linked_doc(variables.get("doctype"), variables.get("docname"), select_employee_field, parent_employee_link_field)
                    if employee:
                        reporting_manager_user_id = fetch_reporting_manager_user(employee, level)
                        if reporting_manager_user_id:
                            log = approval_tracker.append("approval_logs", {
                                "status": "Pending",
                                "role": stage.get("role"),
                                "user": reporting_manager_user_id,
                                "approver_type":stage.get("approver_type"),
                            })
                            log.insert(ignore_permissions=True)
                            create_approval_todo(approval_tracker.doctype, approval_tracker.name, log)

                elif stage.get("approver_type") == "Role":
                    log = approval_tracker.append("approval_logs", {
                        "status": "Pending",
                        "role": stage.get("role"),
                        "approver_type":stage.get("approver_type"),
                    })
                    log.insert(ignore_permissions=True)
                    create_approval_todo(approval_tracker.doctype, approval_tracker.name, log)

                elif stage.get("approver_type") == "User":
                    # Handle User-based approval
                    log = approval_tracker.append("approval_logs", {
                        "status": "Pending",
                        "user": stage.get("user"),
                        "approver_type":stage.get("approver_type"),
                    })
                    log.insert(ignore_permissions=True)
                    create_approval_todo(approval_tracker.doctype, approval_tracker.name, log)
                
                elif stage.get("approver_type") == "Field":
                    # Handle Field-based approval
                    field_name = stage.get("user_field")
                    field_doc = frappe.get_doc(variables.get("doctype"), variables.get("docname"))
                    field_value = field_doc.get(field_name)
                    if field_value:
                        log = approval_tracker.append("approval_logs", {
                            "status": "Pending",
                            "user": field_value,
                            "approver_type":stage.get("approver_type"),
                        })
                        log.insert(ignore_permissions=True)
                        create_approval_todo(approval_tracker.doctype, approval_tracker.name, log)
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


# Helper function to fetch the employee from the current document
def fetch_employee_from_doc(doctype, docname, field_name):
    try:
        doc = frappe.get_doc(doctype, docname)
        actual_field_name = field_name.split(" (")[0]
        return doc.get(actual_field_name)
    except Exception as e:
        return None


# Helper function to fetch employee from the linked document (e.g., Employee doctype)
def fetch_employee_from_linked_doc(doctype, docname, field_name, linked_field_name):
    try:
        doc = frappe.get_doc(doctype, docname)
        actual_field_name = field_name.split(" (")[0]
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
    except Exception as e:
        return None

# Helper function to fetch the reporting manager's user ID based on the 'reports_to' field and level
def fetch_reporting_manager_user(employee_id, level):
    try:
        employee_doc = frappe.get_doc("Employee", employee_id)
        reporting_manager_id = employee_doc.reports_to
        if not reporting_manager_id:
            frappe.log_error(f"Reporting manager not found for Employee {employee_id}", "fetch_reporting_manager_user")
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
            frappe.log_error(f"Unsupported level {level} for Employee {employee_id}", "fetch_reporting_manager_user")
            return None

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "fetch_reporting_manager_user")
        return None
