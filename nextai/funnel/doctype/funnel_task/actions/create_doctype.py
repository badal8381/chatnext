import json
import frappe
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables
from nextai.funnel.doctype.funnel_task import action_return_keys


def create_doctype(action_node, variables):
    node_data = json.loads(action_node.data)

    doctype_info = node_data.get("docTypeJson")
    if doctype_info:
        doctype_info = format_with_variables(doctype_info, variables)

    doctype_info = json.loads(doctype_info)

    new_doc = frappe.new_doc(doctype_info["doctype"])
    doctype_info.pop("doctype")
    new_doc.update(doctype_info)

    new_doc.insert()

    return {
        action_return_keys.result: new_doc.as_dict()
    }
