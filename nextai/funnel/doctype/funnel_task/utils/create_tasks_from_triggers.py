import json

import frappe
from nextai.funnel.doctype.funnel_task.funnel_task import queue_execute_pending_tasks
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import get_action_nodes_from_trigger


def create_tasks_from_triggers(triggers, data=None):
    if data is None:
        data = {}
    if len(triggers):
        workflows = []
        for trigger in triggers:
            workflow = frappe.get_doc({
                "doctype": "Funnel Workflow",
                "funnel": trigger.parent,
                "variables": json.dumps(data, default=str)
            })
            workflow.insert(ignore_permissions=True)
            actions = get_action_nodes_from_trigger(trigger.id)
            for action_node in actions:
                create_new_task(workflow.name, action_node.id, trigger.id, "")
            workflows.append(workflow.name)
        queue_execute_pending_tasks()
        return workflows
    return []
