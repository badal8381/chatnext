import json
import uuid

import frappe

from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)


def chatnext_assistant_ui_action(action_node, variables):
    action_data = json.loads(action_node.data)
    action_type = action_data.get("action_type")

    session = variables.get("session_id")
    user_id = variables.get("user_id")

    message = dict({"action_type": action_type})

    if action_type == "create_document":
        message["doctype"] = action_data["doctype"]
        prefill_json = action_data["prefill_json"]
        prefill_data = format_with_variables(prefill_json, variables)
        prefill_json = json.loads(prefill_data)
        message["prefill_json"] = prefill_json

    if action_type == "update_document":
        document_data = action_data["document_json"]
        document_data = format_with_variables(document_data, variables)
        document_data = json.loads(document_data)
        message["document_data"] = document_data

    if action_type == "redirect_to":
        route = action_data["route"]
        route = format_with_variables(route, variables)
        message["route"] = route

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
                message,
                indent=2,
                default=str,
            ),
        }
    )
    conversation.insert()
    return {}
