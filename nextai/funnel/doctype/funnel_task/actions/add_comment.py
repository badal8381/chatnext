import json

import frappe

from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables


def add_comment(action_node, variables):
    node_data = json.loads(action_node.data)

    doctype = node_data.get("select_doctype")
    docname = node_data.get("name")
    comment = node_data.get("comment")

    docname = format_with_variables(docname, variables)
    comment = format_with_variables(comment, variables)

    doc = frappe.get_doc(doctype, docname)
    doc.add_comment('Comment', comment)
    doc.save(ignore_permissions=True)

    return {}
