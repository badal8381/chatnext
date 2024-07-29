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
    
    options_list = [item['option'] for item in action_data.get('button', [])]
    options_list_str = json.dumps(options_list)


    target_user_data = format_with_variables(target_user_data, variables)
    target_doc_name = format_with_variables(target_doc_name, variables)
    task_name = variables["task_name"]

    approval_doc = frappe.get_doc(
        {
            "doctype": "CN Doc Funnel Actions",
            "status": "pending",
            "user": target_user_data,
            "doc_type": target_doc_type,
            "doc_name": target_doc_name,
            "task": task_name,
            'options_data':options_list_str
        }
    )
    approval_doc.insert(ignore_permissions=True)

    update_task_status(task_name, status=task_states.AWAITING_TRIGGER)

    return {
        action_return_keys.skip_task_creation: True,
        action_return_keys.skip_task_update: True,
    }
