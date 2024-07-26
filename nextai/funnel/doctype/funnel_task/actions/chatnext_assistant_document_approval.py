import json

import frappe

from nextai.funnel.doctype.funnel_task import task_states, action_return_keys
from nextai.funnel.doctype.funnel_task.utils.create_update_task import (
    update_task_status,
)
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)


def chatnext_assistant_document_approval(action_node, variables):
    action_data = json.loads(action_node.data)
    target_doc_type = action_data["doc_type"]
    target_doc_name = action_data["doc_name"]
    is_role_approval = action_data.get("role_approval")
    open_chatnext_assistant = action_data.get("open_chatnext_assistant")
    required_fields = action_data.get("required_fields")

    target_user = None
    target_role = None
    if is_role_approval:
        target_role = format_with_variables(action_data["role_name"], variables)
    else:
        target_user = format_with_variables(action_data["user_id"], variables)

    if required_fields:
        required_fields = format_with_variables(required_fields, variables)

    target_doc_name = format_with_variables(target_doc_name, variables)
    task_name = variables["task_name"]

    approval_doc = frappe.get_doc(
        {
            "doctype": "CN Doc Approval",
            "status": "pending",
            "user": target_user,
            "role": target_role,
            "use_role": bool(is_role_approval),
            "doc_type": target_doc_type,
            "doc_name": target_doc_name,
            "task": task_name,
            "open_chatnext_assistant": bool(open_chatnext_assistant),
            "required_fields": required_fields,
        }
    )
    approval_doc.insert(ignore_permissions=True)

    target_users = [target_user]
    if is_role_approval:
        user_roles = frappe.get_all(
            "Has Role",
            filters={"role": target_role, "parenttype": "user"},
            fields=["parent"],
        )
        target_users = [ur.parent for ur in user_roles]

    add_function = frappe.get_attr("frappe.desk.form.assign_to.add")
    for _target_user in target_users:
        add_function(
            {
                "assign_to": [_target_user],
                "doctype": target_doc_type,
                "name": target_doc_name,
                "description": "You have a new approval request",
            }
        )

    update_task_status(task_name, status=task_states.AWAITING_TRIGGER)

    return {
        action_return_keys.skip_task_creation: True,
        action_return_keys.skip_task_update: True,
    }
