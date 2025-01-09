import json

import frappe
from nextai.funnel.doctype.funnel_task import task_states, action_return_keys
from nextai.funnel.doctype.funnel_task.utils.create_update_task import (
    update_task_status,
)
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)


def chatnext_assistant_multi_actions(action_node, variables):
    action_data = json.loads(action_node.data)

    target_doc_type = action_data["doctype"]
    target_doc_name = action_data["doc_variable"]
    target_user_data = action_data["user_data"]
    open_chatnext_assistant = action_data.get("open_chatnext_assistant")
    show_as_buttons = action_data.get("show_as_buttons")
    options_list = [item['option'] for item in action_data.get('buttons', [])]
    options_list_str = json.dumps(options_list)

    target_user_data = format_with_variables(target_user_data, variables)
    target_doc_name = format_with_variables(target_doc_name, variables)
    task_name = variables["task_name"]

    approval_doc = frappe.get_doc(
        {
            "doctype": "CN Doc Funnel Actions",
            "status": "pending",
            "user_role": target_user_data,
            "doc_type": target_doc_type,
            "doc_name": target_doc_name,
            "task": task_name,
            'options_data': options_list_str,
            'open_chatnext_assistant': bool(open_chatnext_assistant),
            'show_as_buttons': bool(show_as_buttons)
        }
    )
    approval_doc.insert(ignore_permissions=True)

    assign_error_messages = []

    if not action_data.get('do_not_assign'):
        target_users = [target_user_data]
        is_user = frappe.db.exists('User', target_user_data)

        if not is_user:
            user_roles = frappe.get_all(
                "Has Role",
                filters={"role": target_user_data, "parenttype": "user"},
                fields=["parent"],
            )
            target_users = [ur.parent for ur in user_roles]

        add_function = frappe.get_attr("frappe.desk.form.assign_to.add")
        for _target_user in target_users:
            try:
                add_function(
                    {
                        "assign_to": [_target_user],
                        "doctype": target_doc_type,
                        "name": target_doc_name,
                        "description": "You have a new approval request",
                    }
                )
            except Exception as e:
                assign_error_messages.append([target_doc_type, target_doc_name, _target_user, str(e)])

    update_task_status(task_name, status=task_states.AWAITING_TRIGGER)

    return {
        action_return_keys.skip_task_creation: True,
        action_return_keys.skip_task_update: True,
        action_return_keys.result: {
            "assignment_error_messages": assign_error_messages
        }
    }
