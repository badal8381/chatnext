import json

import frappe

from nextai.funnel.doctype.funnel_task import action_return_keys
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables


def frappe_exec_dotted_path(action_node, variables):
    node_data = json.loads(action_node.data)
    dotted_path = node_data["dotted_path"]
    payload = node_data.get("payload")
    enqueue = node_data.get("enqueue")
    payload = format_with_variables(payload, variables)
    payload = json.loads(payload) if payload else {}
    payload = {
        "variables": variables,
        **payload
    }

    if enqueue:
        frappe.enqueue(
            dotted_path,
            queue="long",
            is_async=True,
            **payload
        )
        return {
            action_return_keys.result: "Enqueued"
        }
    result = frappe.call(dotted_path, **payload)

    return {
        action_return_keys.result: result
    }
