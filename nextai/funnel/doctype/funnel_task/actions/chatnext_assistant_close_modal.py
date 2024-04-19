import json
import uuid

import frappe


def chatnext_assistant_close_modal(action_node, variables):
    session = variables.get("session_id")
    user_id = variables.get("user_id")

    conversation = frappe.get_doc(
        {
            "doctype": "CNA Conversation",
            "status": "pending",
            "user": user_id,
            "session": session,
            "id": str(uuid.uuid4()),
            "author": "Bot",
            "message_type": "UI Action",
            "message": json.dumps(
                {
                    "action_type": "close_modal"
                },
                indent=2,
                default=str,
            ),
        }
    )
    conversation.insert()
    return {}
