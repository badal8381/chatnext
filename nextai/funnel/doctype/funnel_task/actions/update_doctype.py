import json
import frappe
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)
from nextai.funnel.doctype.funnel_task import action_return_keys


def update_doctype(action_node, variables):
    node_data = json.loads(action_node.data)

    doctype_info = node_data.get("docTypeJson")
    if doctype_info:
        doctype_info = format_with_variables(doctype_info, variables)

    doctype_info = json.loads(doctype_info)

    existing_doc = frappe.get_doc(doctype_info["doctype"], doctype_info["name"])

    doctype_info.pop("doctype")
    doctype_info.pop("name")

    existing_doc.update(doctype_info)

    existing_doc.save(ignore_permissions=True)

    return {action_return_keys.result: existing_doc.as_dict()}
