import json
import frappe
from frappe.core.doctype.communication.email import make as create_email
from nextai.funnel.doctype.funnel_task import task_states, action_return_keys
from nextai.funnel.doctype.funnel_task.utils.create_update_task import update_task_status
from nextai.funnel.doctype.funnel_task.utils.todo_utils import create_approval_todo
from nextai.funnel.doctype.funnel_task.actions.fetch_approval_matrix import fetch_approval_matrix
from frappe.utils.jinja import render_template

def chatnext_dynamic_multi_actions(action_node, variables):
    try:
        node_data = json.loads(action_node.data)
        variable_doc=variables.get("doc")
        variables["doctype"] = variable_doc.get("doctype")
        variables["docname"] = variable_doc.get("name")        
        result = fetch_approval_matrix(action_node, variables)
        matching_rules = result.get("matching_rules") or []
        if not matching_rules:
            raise ValueError("No matching approval rules found")

        matrix_name = matching_rules[0].get("name")
        matrix_doc = frappe.get_doc("Approval Policy Matrix", matrix_name)
        approval_mode = matrix_doc.approval_mode or "Sequential"
        allow_skip = matrix_doc.allow_skip_missing_level or 0
        restart_from_rejection = matrix_doc.restart_from_rejection_point or 0
        todo_category=matrix_doc.todo_category or "Approval Matrix"

        approval_stages = [stage.as_dict() for stage in matrix_doc.approval_stages]
        if not approval_stages:
            raise ValueError("No approval stages defined")

        if restart_from_rejection:
            prev = frappe.get_all("Approval Tracker", filters={
                "doc_type": variables["doctype"],
                "doc_name": variables["docname"],
                "approval_matrix": matrix_name,
                "status": "Rejected",
                "restart_from_rejection_point": 1
            }, order_by="creation desc", limit=1)
            if prev:
                tracker = frappe.get_doc("Approval Tracker", prev[0].name)
                rejected = next((l for l in tracker.approval_logs if l.status == "Rejected"), None)
                if rejected:
                    rejected.status = "Pending"
                    rejected.approval_time = None
                    rejected.save()
                    create_approval_todo(tracker.doctype, tracker.name, rejected)
                    update_task_status(variables["task_name"], task_states.AWAITING_TRIGGER)
                    tracker.status = "Pending"
                    tracker.save(ignore_permissions=True)
                    return {
                        action_return_keys.result: {"approval_tracker": tracker.name},
                        action_return_keys.skip_task_creation: True,
                        action_return_keys.skip_task_update: True
                    }

        approval_tracker = frappe.get_doc({
            "doctype": "Approval Tracker",
            "status": "Pending",
            "doc_type": variables["doctype"],
            "doc_name": variables["docname"],
            "task": variables["task_name"],
            "approval_matrix": matrix_name,
            "current_approval_step": 0,
            "approval_mode": approval_mode,
            "approval_stages": approval_stages,
            "allow_skip_missing_level": allow_skip,
            "restart_from_rejection_point": restart_from_rejection,
            "todo_category":todo_category
        }).insert(ignore_permissions=True)

        doc = frappe.get_doc(variables["doctype"], variables["docname"])

        def add_log_or_skip(stage, user=None, role=None):
            approver_type = stage.get("approver_type")
            update_field = stage.get("update_field")
            update_value = stage.get("update_value")
            email_template = stage.get("email_template")
            approval_email_recipient=stage.get("approval_email_recipient")
            field_to_update_on_rejection = stage.get("field_to_update_on_rejection")
            new_value_on_rejection = stage.get("new_value_on_rejection")
            rejection_email_template = stage.get("rejection_email_template")
            rejection_email_recipient = stage.get("rejection_email_recipient")
            form_for_approval = stage.get("form_for_approval")
            form_for_rejection = stage.get("form_for_rejection")
            approval_timeline_in_days = stage.get("approval_timeline_in_days")
            before_approval_email_template=stage.get("before_approval_email_template")
            cc_applicable=stage.get("cc_applicable")
            cc_based_on=stage.get("cc_based_on")
            cc_employee_field=stage.get("cc_employee_field")
            cc_role=stage.get("cc_role"),
            allow_revoke=stage.get("allow_revoke")
            if not user and not role:
                if allow_skip:
                    approval_tracker.append("approval_logs", {
                        "status": "Skipped",
                        "role": None,
                        "user": None,
                        "approver_type": approver_type,
                        "update_field": update_field,
                        "update_value": update_value,
                        "email_template": email_template,
                        "approval_email_recipient": approval_email_recipient,
                        "field_to_update_on_rejection": field_to_update_on_rejection,
                        "new_value_on_rejection": new_value_on_rejection,
                        "rejection_email_template": rejection_email_template,
                        "rejection_email_recipient": rejection_email_recipient,
                        "form_for_approval": form_for_approval,
                        "form_for_rejection": form_for_rejection,
                        "todo_category":todo_category,
                        "cc_applicable":cc_applicable,
                        "cc_based_on":cc_based_on,
                        "cc_employee_field":cc_employee_field,
                        "cc_role":cc_role,
                        "allow_revoke":allow_revoke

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
                "update_value": update_value,
                "email_template": email_template,
                "approval_email_recipient": approval_email_recipient,
                "field_to_update_on_rejection": field_to_update_on_rejection,
                "new_value_on_rejection": new_value_on_rejection,
                "rejection_email_template": rejection_email_template,
                "rejection_email_recipient": rejection_email_recipient,
                "form_for_approval": form_for_approval,
                "form_for_rejection": form_for_rejection,
                "todo_category":todo_category,
                "approval_timeline_in_days": approval_timeline_in_days,
                "before_approval_email_template":before_approval_email_template,
                "cc_applicable":cc_applicable,
                "cc_based_on":cc_based_on,
                "cc_employee_field":cc_employee_field,
                "cc_role":cc_role,
                "allow_revoke":allow_revoke

            })
            log.insert(ignore_permissions=True)
            create_approval_todo(approval_tracker.doctype, approval_tracker.name, log)

            return True

        def resolve_stage(stage):
            t = stage.get("approver_type")
            if t == "Level":
                level = stage.get("level")
                emp_field = matrix_doc.select_employee_field
                parent_link = matrix_doc.parent_employee_link_field
                emp = fetch_employee_from_doc(doc.doctype, doc.name, emp_field) \
                    if parent_link == "doc" \
                    else fetch_employee_from_linked_doc(doc.doctype, doc.name, emp_field, parent_link)
                user = fetch_reporting_manager_user(emp, level) if emp else None
                return add_log_or_skip(stage, user=user, role=stage.get("role"))

            if t == "User":
                u = stage.get("user")
                return add_log_or_skip(stage, user=u if frappe.db.exists("User", u) else None)

            if t == "Role":
                r = stage.get("role")
                has = frappe.get_all("Has Role", filters={"role": r}, fields=["parent"])
                return add_log_or_skip(stage, user=None, role=r if has else None)

            if t == "Field":
                u = doc.get(stage.get("user_field"))
                return add_log_or_skip(stage, user=u if frappe.db.exists("User", u) else None)

            return add_log_or_skip(stage)

        if approval_mode == "Sequential":
            for idx, stage in enumerate(approval_stages):
                if resolve_stage(stage):
                    approval_tracker.current_approval_step = idx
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
