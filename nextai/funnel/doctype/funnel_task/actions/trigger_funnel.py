import json

import frappe

from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import get_action_nodes_from_trigger


def trigger_funnel(action_node, variables):
    node_data = json.loads(action_node.data)
    selected_funnel = node_data["selected_funnel"]
    variable_payload = node_data["variable_payload"]
    if variable_payload:
        variable_payload = format_with_variables(variable_payload, variables)
        variable_payload = json.loads(variable_payload)
    else:
        variable_payload = {}

    published_funnel = frappe.get_last_doc("Funnel Published", {"funnel": selected_funnel, "published": 1})
    if published_funnel.name:
        funnel_defination = frappe.get_last_doc("Funnel Definition", {
            "parent": published_funnel.name,
            "parenttype": "Funnel Published",
            "type": "on_funnel_trigger"
        })
        if funnel_defination.name:
            actions = get_action_nodes_from_trigger(funnel_defination.id)

            workflow = frappe.get_doc({
                "doctype": "Funnel Workflow",
                "funnel": funnel_defination.parent,
                "variables": json.dumps(variable_payload, indent=2, default=str)
            })
            workflow.insert()
            for action_node in actions:
                create_new_task(workflow.name, action_node.id, funnel_defination.id, "", task_info={
                    "trigger": 'by_funnel',
                    "funnel": selected_funnel,
                    "published_funnel": published_funnel.name,
                })
            frappe.enqueue('nextai.funnel.doctype.funnel_task.funnel_task.execute_all_pending_tasks',
                           is_async=True, enqueue_after_commit=True)
    return {}
