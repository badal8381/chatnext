import json

import frappe
from nextai.funnel.doctype.funnel_task import action_return_keys
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables


def submit_doc(action_node, variables):
    node_data = json.loads(action_node.data)

    target_doctype = format_with_variables(node_data["target_doctype"], variables)
    target_docname = format_with_variables(node_data["target_docname"], variables)

    target_doc = frappe.get_doc(target_doctype, target_docname)
    target_doc.submit()

    return {
        action_return_keys.result: {
            'doctype': target_doctype,
            'docname': target_docname
        }
    }
