import json
import uuid

import frappe
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)


def chatnext_assistant_message(action_node, variables):
    action_data = json.loads(action_node.data)

    session = variables.get("session_id")
    user_id = variables.get("user_id")

    message = action_data.get("message")
    message = format_with_variables(message, variables)

    message_type = "Html" if action_data.get("renderAsHtml") else "Text"
    conversation = frappe.get_doc(
        {
            "doctype": "CNA Conversation",
            "status": "default",
            "user": user_id,
            "session": session,
            "id": str(uuid.uuid4()),
            "author": "Bot",
            "message_type": message_type,
            "message": message,
        }
    )
    conversation.insert()
    return {}
