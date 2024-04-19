import json
from datetime import datetime

import frappe

from nextai.funnel.doctype.funnel_task import task_states


def create_new_task(workflow_id, target_node_id, trigger_node_id, parent_task_name, after=datetime.now(),
                    task_info=None,
                    status=task_states.PENDING, target_node_name=None):
    if not target_node_name:
        node_doc = frappe.get_doc("Funnel Definition", {"id": target_node_id})
        target_node_name = node_doc.type

    task = json.loads(json.dumps({
        "doctype": "Funnel Task",
        "workflow": workflow_id,
        "trigger_after": str(after),
        "target_node_id": target_node_id,
        "trigger_node_id": trigger_node_id,
        "execution_status": status,
        "target_node_name": target_node_name,
        "parent_task": parent_task_name,
        "info": json.dumps(task_info, default=str, indent=6) if task_info else None
    }, default=str))
    frappe.get_doc(task).insert(ignore_permissions=True)
    frappe.db.commit()


def update_task_status(task, status, result=None):
    task = frappe.get_doc("Funnel Task", task if isinstance(task, str) else task["name"])
    task.execution_status = status
    if result:
        task.result = json.dumps(result, default=str, indent=6)
    task.save(ignore_permissions=True)
    frappe.db.commit()
