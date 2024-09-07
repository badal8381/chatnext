import json

from nextai.funnel.doctype.funnel_task import task_states, action_return_keys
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
from nextai.personal_whatsapp_integration.doctype.cn_pw_whatsapp_message.cn_pw_whatsapp_message import (
    send_personal_whatsapp_message,
)


def get_contact_id(node_data, variables):
    conversation_type = node_data["conversation_type"]
    conversation_type = format_with_variables(conversation_type, variables)
    contact_id = None
    if conversation_type == "personal":
        user_id = node_data["user_id"]
        user_id = format_with_variables(user_id, variables)
        contact_id = user_id
    elif conversation_type == "group":
        group_id = node_data["group_id"]
        group_id = format_with_variables(group_id, variables)
        contact_id = group_id
    else:
        receiver_id = node_data["receiver_id"]
        receiver_id = format_with_variables(receiver_id, variables)
        contact_id = receiver_id
    return contact_id


def personal_whatsapp_ai_qa_agent(action_node, variables):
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
                node_data = json.loads(action_node.data)
                session_id = node_data["session_id"]
                session_id = format_with_variables(session_id, variables)
                contact_id = get_contact_id(node_data, variables)
                send_personal_whatsapp_message(contact_id, session_id, message_text)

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
