import json

import frappe

from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)
from nextai.personal_whatsapp_integration.doctype.cn_pw_whatsapp_message.cn_pw_whatsapp_message import (
    format_whatsapp_id,
    format_whatsapp_group_id,
)


def personal_whatsapp_send_poll(action_node, variables):
    node_data = json.loads(action_node.data)

    session_id = node_data["session_id"]
    session_id = format_with_variables(session_id, variables)

    chat_type = node_data["chatType"]

    poll_name = node_data["poll_name"]
    poll_name = format_with_variables(poll_name, variables)

    poll_options = format_with_variables(node_data["poll_options"], variables)

    multiple_answers = False
    if node_data["multiple_answers"]:
        multiple_answers = True

    if chat_type == "personal":
        user_id = format_with_variables(node_data["user_id"], variables)
        user_id = format_whatsapp_id(user_id)
        poll_data = {
            "session": session_id,
            "poll_name": poll_name,
            "user_id": user_id,
            "type": "Outgoing",
            "conversation_type": "Personal",
            "message_type": "Poll",
            "options": poll_options,
            "multiple_answers": multiple_answers,
        }
    else:
        group_id = format_with_variables(node_data["group_id"], variables)
        group_id = format_whatsapp_group_id(group_id)
        poll_data = {
            "session": session_id,
            "poll_name": poll_name,
            "user_id": group_id,
            "type": "Outgoing",
            "conversation_type": "Group",
            "message_type": "Poll",
            "options": poll_options,
            "multiple_answers": multiple_answers,
        }
    doc = frappe.new_doc("CN PW Whatsapp Message")
    doc.update(poll_data)
    doc.before_save()
    doc.insert(ignore_permissions=True)
    doc.send()
    return {}


#
