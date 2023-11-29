import json

import frappe

from nextai.funnel.doctype.funnel_task.funnel_task import create_new_task, queue_execute_pending_tasks, set_funnel_user
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import get_action_nodes_from_trigger


# nextai.funnel.doctype.funnel_task.triggers.on_manual_trigger.trigger
@frappe.whitelist()
def trigger(trigger_name, doctype, doctype_name):
    set_funnel_user()
    trigger_doc = frappe.get_doc("Funnel Definition", trigger_name)
    actions = get_action_nodes_from_trigger(trigger_doc.id)

    workflow = frappe.get_doc({
        "doctype": "Funnel Workflow",
        "funnel": trigger_doc.parent,
        "variables": json.dumps({})
    })
    workflow.insert(ignore_permissions=True)
    for action_node in actions:
        create_new_task(workflow.name, action_node.id, trigger_doc.id, "", task_info={
            "trigger": 'manual',
            "doctype": doctype,
            "name": doctype_name
        })
    queue_execute_pending_tasks()
