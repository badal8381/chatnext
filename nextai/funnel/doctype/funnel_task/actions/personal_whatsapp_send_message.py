import json

import frappe

from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)
from nextai.personal_whatsapp_integration.doctype.cn_pw_whatsapp_message.cn_pw_whatsapp_message import (
    format_whatsapp_group_id,
    format_whatsapp_id,
)


def personal_whatsapp_send_message(action_node, variables):

    node_data = json.loads(action_node.data)

    session_id = node_data["session_id"]
    body = node_data["message"]

    session_id = format_with_variables(session_id, variables)
    body = format_with_variables(body, variables)
    user_id = frappe.db.get_value(
        "CN PW Whatsapp Session", {"session_id": session_id}, "user_id"
    )
    if node_data["conversation_type"] == "personal":

        user_id = format_with_variables(node_data["user_id"], variables)
        user_id = format_whatsapp_id(user_id)

        message_data = {
            "session": session_id,
            "body": body,
            "user_id": user_id,
            "type": "Outgoing",
            "conversation_type": "Personal",
            "message_type": "Text",
        }
    elif node_data["conversation_type"] == "group":

        group_id = format_with_variables(node_data["group_id"], variables)
        group_id = format_whatsapp_group_id(group_id)
        message_data = {
            "session": session_id,
            "body": body,
            "group_id": group_id,
            "user_id": user_id,
            "type": "Outgoing",
            "conversation_type": "Group",
            "message_type": "Text",
        }
    doc = frappe.new_doc("CN PW Whatsapp Message")
    doc.update(message_data)
    doc.before_save()
    message_id = doc.send()
    variables["message_id"] = message_id
    doc.insert(ignore_permissions=True)
    return {"result": message_id}
