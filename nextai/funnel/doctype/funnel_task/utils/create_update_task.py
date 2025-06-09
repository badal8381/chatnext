import json
from datetime import datetime

import frappe

from nextai.funnel.doctype.funnel_task import task_states


def create_new_task(
    workflow_id,
    target_node_id,  # TODO: remove usage
    trigger_node_id,
    parent_task_name,
    after=datetime.now(),
    task_info=None,
    status=task_states.PENDING,
    target_node_name=None,  # TODO: remove usage
    target_node=None,
):
    if not target_node:
        target_node = frappe.get_doc("Funnel Definition", {"id": target_node_id})

    if not target_node_id:
        target_node_id = target_node.get("id")

    if not target_node_name:
        target_node_name = target_node.get("type")

    target_node_data = frappe.parse_json(target_node.data)
    execute_immediately = target_node_data.get("skip_queue_and_execute_immediately")

    task = json.loads(
        json.dumps(
            {
                "doctype": "Funnel Task",
                "workflow": workflow_id,
                "trigger_after": str(after),
                "target_node_id": target_node_id,
                "trigger_node_id": trigger_node_id,
                "execution_status": status,
                "target_node_name": target_node_name,
                "parent_task": parent_task_name,
                "info": json.dumps(
                    {
                        "task_was_queued": not execute_immediately,
                        **(task_info if task_info else {}),
                    },
                    default=str,
                    indent=6,
                ),
            },
            default=str,
        )
    )
    task_doc = frappe.get_doc(task).insert(ignore_permissions=True)
    frappe.db.commit()
    if execute_immediately:
        task_doc.execute()


def update_task_status(task, status, result=None, update_data=None):
    task = frappe.get_doc(
        "Funnel Task", task if isinstance(task, str) else task.get("name")
    )
    task.execution_status = status
    if result:
        task.result = json.dumps(result, default=str, indent=4)
    if update_data:
        task.update(update_data)
    task.save(ignore_permissions=True)
    frappe.db.commit()
    return task
