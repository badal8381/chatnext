import json

import frappe
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables


def copy_doc_fields(action_node, variables):
    node_data = json.loads(action_node.data)
    source_doctype = node_data["source_doctype"]
    source_docname = format_with_variables(node_data["source_docname"], variables)
    source_doc = frappe.get_doc(source_doctype, source_docname)

    target_doctype = node_data["target_doctype"]
    target_docname = format_with_variables(node_data["target_docname"], variables)
    target_doc = frappe.get_doc(target_doctype, target_docname)

    doc_fields = node_data['fields']

    for doc_field in doc_fields:
        source_field = doc_field['source_field']
        target_field = doc_field['target_field']
        source_value = source_doc.get(source_field)
        target_doc.set(target_field, source_value)

    target_doc.save()

    return {}
