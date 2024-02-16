import json

import frappe

from nextai.funnel.doctype.funnel_task import action_return_keys


def set_chatbot_status(action_node, variables):
    node_data = json.loads(action_node.data)

    if not variables.get("contact_name"):
        raise Exception("No WhatsApp contact found in variables")

    if node_data.get("status") == "enabled":
        frappe.db.set_value("Contact", variables["contact_name"], "chatbot_disabled", 0)
    else:
        frappe.db.set_value("Contact", variables["contact_name"], "chatbot_disabled", 1)

    return {
        action_return_keys.result: node_data.get("status"),
    }
