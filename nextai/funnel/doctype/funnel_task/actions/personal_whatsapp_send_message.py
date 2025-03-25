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
    user_id = frappe.get_value(
        "CN PW Whatsapp Session", {"name": session_id}, "user_id"
    )
    doc = frappe.new_doc("CN PW Whatsapp Message")
    doc.update(
        {
            "session": session_id,
            "body": body,
            "user_id": user_id,
            "type": "Outgoing",
            "message_type": "Text",
        }
    )
    group_id = None
    if node_data["conversation_type"] == "personal":
        user_id = format_with_variables(node_data["user_id"], variables)
        user_id = format_whatsapp_id(user_id)
        doc.update(
            {
                "user_id": user_id,
                "conversation_type": "Personal",
            }
        )
    elif node_data["conversation_type"] == "group":
        group_id = format_with_variables(node_data["group_id"], variables)
        group_id = format_whatsapp_group_id(group_id)
        doc.update({"group_id": group_id, "conversation_type": "Group"})
    else:
        receiver_id = format_with_variables(node_data["receiver_id"], variables)
        if receiver_id.endswith("@g.us"):
            doc.update({"group_id": receiver_id, "conversation_type": "Group"})
        else:
            receiver_id = format_with_variables(node_data["receiver_id"], variables)
            return {"result": receiver_id}
            receiver_id = format_whatsapp_id(receiver_id)
            doc.update(
                {
                    "user_id": receiver_id,
                    "conversation_type": "Personal",
                }
            )
    doc.before_save()
    doc.insert(ignore_permissions=True)
    message_id = doc.send()
    return {"result": message_id}
