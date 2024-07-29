import json

import frappe

from nextai.funnel.doctype.funnel_task import task_states, action_return_keys
from nextai.funnel.doctype.funnel_task.utils.create_update_task import (
    update_task_status,
)
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)

def extract_options(data):
    data 
    options = []

    if data['reply_options_type'] == 'list':
        options = [item['option'] for item in data.get('list', [])]
    elif data['reply_options_type'] == 'button':
        options = [item['option'] for item in data.get('button', [])]
    
    return options


def chatnext_assistant_Multi_select(action_node, variables):
    action_data = json.loads(action_node.data)
    target_doc_type = action_data["doc_type"]
    target_doc_name = action_data["doc_name"]
    target_user_id = action_data["user_id"]
    options_list = extract_options(action_data)
    options_list_str = json.dumps(options_list)


    target_user_id = format_with_variables(target_user_id, variables)
    target_doc_name = format_with_variables(target_doc_name, variables)
    task_name = variables["task_name"]

    approval_doc = frappe.get_doc(
        {
            "doctype": "CN Doc Funnel Actions",
            "status": "pending",
            "user": target_user_id,
            "doc_type": target_doc_type,
            "doc_name": target_doc_name,
            "task": task_name,
            'options_data':options_list_str
        }
    )
    approval_doc.insert(ignore_permissions=True)

    add_function = frappe.get_attr("frappe.desk.form.assign_to.add")
    add_function(
        {
            "assign_to": [target_user_id],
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
