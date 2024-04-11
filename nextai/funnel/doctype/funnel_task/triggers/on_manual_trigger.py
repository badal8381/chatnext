import json

import frappe

from nextai.funnel.doctype.funnel_task.funnel_task import create_new_task, queue_execute_pending_tasks, set_funnel_user
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import get_action_nodes_from_trigger


# nextai.funnel.doctype.funnel_task.triggers.on_manual_trigger.trigger
@frappe.whitelist()
def trigger(trigger_name, doctype, doctype_name, variables=None):
    if variables is None:
        variables = {}
    user_id = frappe.session.user
    set_funnel_user()
    trigger_doc = frappe.get_doc("Funnel Definition", trigger_name)
    actions = get_action_nodes_from_trigger(trigger_doc.id)
    doc = frappe.get_doc(doctype, doctype_name)
    workflow = frappe.get_doc({
        "doctype": "Funnel Workflow",
        "funnel": trigger_doc.parent,
        "variables": json.dumps({
            "doc": doc.as_dict(),
            "event": "manual_trigger",
            "trigger_user_id": user_id,
            **variables
        }, default=str)
    })
    workflow.insert()
    workflow.reload()
    for action_node in actions:
        create_new_task(workflow.name, action_node.id, trigger_doc.id, "", task_info={
            "trigger": 'manual',
            "doctype": doctype,
            "name": doctype_name
        })
    queue_execute_pending_tasks()
    return workflow
