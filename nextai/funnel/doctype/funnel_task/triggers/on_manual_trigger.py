import json

import frappe

from nextai.funnel.doctype.funnel_task.funnel_task import create_new_task
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import get_action_nodes_from_trigger


# nextai.funnel.doctype.funnel_task.triggers.on_manual_trigger.trigger
@frappe.whitelist()
def trigger(trigger_name, doctype, doctype_name):
    trigger = frappe.get_doc("Funnel Definition", trigger_name)
    actions = get_action_nodes_from_trigger(trigger.id)
    doc = frappe.get_doc(doctype, doctype_name)
    data = {
        "doc": doc.as_dict(),
        "event": 'manual'
    }
    data = json.loads(json.dumps(data, default=str))
    for action_node in actions:
        new_task = create_new_task(data, action_node.id, trigger.id, "", task_info={
            "trigger": 'manual',
            "doctype": doctype,
            "name": doctype_name
        })
        frappe.get_doc(new_task).insert(ignore_permissions=True)
