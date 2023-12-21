import json

import frappe

from nextai.funnel.doctype.funnel_task import action_return_keys


def set_chatbot_status(action_node, variables):
    node_data = json.loads(action_node.data)

    if not variables.get("contact_name"):
        raise Exception("No WhatsApp contact found in variables")

    existing_doc = frappe.get_doc("Contact", variables["contact_name"])

    if node_data.get("status") == "enabled":
        existing_doc.update({
            "chatbot_disabled": 0
        })
    else:
        existing_doc.update({
            "chatbot_disabled": 1
        })

    existing_doc.save()

    return {
        action_return_keys.result: node_data.get("status"),
    }
