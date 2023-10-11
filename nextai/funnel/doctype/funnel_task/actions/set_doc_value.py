import json

import frappe

from nextai.funnel.doctype.funnel_task import action_return_keys


def set_doc_value(action_node, task_data):
    node_data = json.loads(action_node.data)
    src_doc = task_data['doc']
    doc = frappe.get_doc(src_doc["doctype"], src_doc["name"])

    doc.set(node_data["field"], node_data["value"])

    doc.save()
    return {
        action_return_keys.result: {
            **task_data,
            "doc": doc.as_dict()
        }
    }
