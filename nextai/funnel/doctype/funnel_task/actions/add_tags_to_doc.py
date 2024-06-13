import ast
import json

import frappe

from frappe.desk.doctype.tag.tag import add_tag
from nextai.funnel.doctype.funnel_task import action_return_keys
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)


def parse_tags(tags):
    try:
        parsed_tags = json.loads(tags)
        if isinstance(parsed_tags, list):
            return parsed_tags
    except (json.JSONDecodeError, TypeError):
        pass

    try:
        parsed_tags = ast.literal_eval(tags)
        if isinstance(parsed_tags, list):
            return parsed_tags
    except (ValueError, SyntaxError):
        pass

    if isinstance(tags, str):
        return [tag.strip() for tag in tags.split(",")]

    if isinstance(tags, list):
        return tags

    return []


def add_tags_to_doc(action_node, variables):
    node_data = json.loads(action_node.data)

    tags = format_with_variables(node_data.get("tags", ""), variables)
    doctype = node_data.get("doctype")
    docname = node_data.get("docname")

    tags = parse_tags(tags)

    doctype = format_with_variables(doctype, variables)
    docname = format_with_variables(docname, variables)

    user = frappe.session.user

    frappe.set_user("Administrator")

    for tag in tags:
        add_tag(tag, doctype, docname)

    frappe.set_user(user)

    return {action_return_keys.result: tags}
