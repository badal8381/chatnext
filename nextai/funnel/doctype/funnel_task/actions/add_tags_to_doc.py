import ast
import json

import frappe

from frappe.desk.doctype.tag.tag import add_tag
from nextai.funnel.doctype.funnel_task import action_return_keys
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)


def add_tags_to_doc(action_node, variables):
    node_data = json.loads(action_node.data)

    tags = format_with_variables(node_data.get("tags", ""), variables)
    doctype = node_data.get("doctype")
    docname = node_data.get("docname")

    tags = ast.literal_eval(tags)

    doctype = format_with_variables(doctype, variables)
    docname = format_with_variables(docname, variables)

    user = frappe.session.user

    frappe.set_user("Administrator")

    for tag in tags:
        add_tag(tag, doctype, docname)

    frappe.set_user(user)

    return {action_return_keys.result: tags}
