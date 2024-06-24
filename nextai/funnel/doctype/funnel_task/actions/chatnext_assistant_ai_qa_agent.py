import json
import uuid

import frappe

from nextai.funnel.doctype.funnel_task import action_return_keys, task_states
from nextai.funnel.doctype.funnel_task.chat_agent_apis import (
    create_thread,
    interact_with_ai,
)
from nextai.funnel.doctype.funnel_task.utils.create_update_task import (
    update_task_status,
)
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)


def chatnext_assistant_ai_qa_agent(action_node, variables):
    node_data = json.loads(action_node.data)
    assistant_id = node_data["assistant_id"]
    openai_thread_id = create_thread()

    task_name = variables["task_name"]
    variables["openai_thread_id"] = openai_thread_id
    message_body = node_data.get("first_message_to_send")
    if message_body:
        message_body = format_with_variables(message_body, variables)
    if message_body:
        ai_response = interact_with_ai(
            assistant_id, variables["openai_thread_id"], message_body
        )
        variables["last_ai_response"] = ai_response
        response_type = ai_response.get("type")
        if response_type == "message":
            message_text = ai_response.get("content")
            if message_text:
                user_id = variables.get("user_id")
                session = variables.get("session_id")
                conversation = frappe.get_doc(
                    {
                        "doctype": "CNA Conversation",
                        "status": "default",
                        "user": user_id,
                        "session": session,
                        "id": str(uuid.uuid4()),
                        "author": "Bot",
                        "message_type": "Text",
                        "message": message_text,
                    }
                )
                conversation.insert()
        else:
            raise Exception("Invalid response type received from AI assistant")
    update_task_status(task_name, status=task_states.AWAITING_TRIGGER)

    return {
        action_return_keys.result: {
            "openai_thread_id": openai_thread_id,
            "ai_response": variables.get("last_ai_response"),
        },
        action_return_keys.skip_task_creation: True,
        action_return_keys.skip_task_update: True,
    }
