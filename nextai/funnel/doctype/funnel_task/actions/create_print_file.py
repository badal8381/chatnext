import json

import frappe

from nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message import create_print_file_url


def create_print_file(action_node, variables):
    node_data = json.loads(action_node.data)
    doctype = node_data["doctype"]
    docname = node_data["docname"]
    variable_path = node_data["variable_path"]

    current_user = frappe.session.user
    frappe.set_user("Administrator")
    path = create_print_file_url(doctype, docname, "test.pdf", "standard")
    frappe.set_user(current_user)

    variables[variable_path] = path

    return {}
