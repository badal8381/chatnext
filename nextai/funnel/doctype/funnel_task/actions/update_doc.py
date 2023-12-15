import json

import frappe

from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables


def update_doc(action_node, variables):
    node_data = json.loads(action_node.data)
    src_doc = variables['doc']
    doc = frappe.get_doc(src_doc["doctype"], src_doc["name"])
    value = format_with_variables(node_data["value"], variables)
    doc.set(node_data["field"], format_with_variables(value, variables))
    doc.save()
    return {}
