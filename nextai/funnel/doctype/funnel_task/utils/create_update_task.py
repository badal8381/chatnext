import json
import traceback
from datetime import datetime

import frappe

from nextai.funnel.doctype.funnel_task import task_states


def create_new_task(data, target_node_id, trigger_node_id, parent_task_name, after=datetime.now(), task_info=None,
                    status=task_states.PENDING):
    if data.get("doc") and data.get("doc").get("name") and data.get("doc").get("doctype"):
        data["doc"] = {
            "name": data.get("doc").get("name"),
            "doctype": data.get("doc").get("doctype")
        }
    if not task_info:
        stack_trace = traceback.format_stack()
        task_info = {
            "stack": stack_trace
        }
    else:
        task_info["stack"] = traceback.format_stack()

    task = json.loads(json.dumps({
        "doctype": "Funnel Task",
        "data": data,
        "trigger_after": str(after),
        "target_node_id": target_node_id,
        "trigger_node_id": trigger_node_id,
        "execution_status": status,
        "parent_task": parent_task_name,
        "info": json.dumps(task_info, default=str, indent=6) if task_info else None
    }, default=str))
    frappe.get_doc(task).insert(ignore_permissions=True)


def update_task_status(task, status, result=None):
    task = frappe.get_doc("Funnel Task", task["name"])
    task.execution_status = status
    if result:
        task.result = json.dumps(result, default=str, indent=6)
    task.save(ignore_permissions=True)
