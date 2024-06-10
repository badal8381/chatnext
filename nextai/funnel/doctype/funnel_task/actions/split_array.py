import json

import frappe

from nextai.funnel.doctype.funnel_task import action_return_keys
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import (
    get_next_action_nodes,
)


def split_array(action_node, variables):
    node_data = json.loads(action_node.data)
    array_json = node_data["array_json"]
    array_element_variable = node_data["array_element_variable"]
    if array_json:
        array_json = format_with_variables(array_json, variables)
        array_json = json.loads(array_json)
    else:
        array_json = []

    current_task_doc = frappe.get_doc("Funnel Task", variables["task_name"])
    current_node_id = current_task_doc.target_node_id
    current_workflow_doc = frappe.get_doc("Funnel Workflow", current_task_doc.workflow)
    for array_element in array_json:
        variable_payload = {**variables, array_element_variable: array_element}
        workflow = frappe.get_doc(
            {
                "doctype": "Funnel Workflow",
                "funnel": current_workflow_doc.funnel,
                "variables": json.dumps(variable_payload, indent=2, default=str),
            }
        )
        workflow.insert(ignore_permissions=True)

        actions = get_next_action_nodes(current_node_id)
        for action_node in actions:
            create_new_task(
                workflow.name,
                action_node.id,
                current_node_id,
                variables["task_name"],
                task_info={
                    "trigger": "array loop",
                },
            )
    return {
        action_return_keys.skip_task_creation: True,
    }
