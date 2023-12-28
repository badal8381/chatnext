import json

from nextai.funnel.doctype.funnel_task import action_return_keys, task_states
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables
from nextai.utils import send_authed_core_request
from nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message import send_message


def interact_with_ai(assistant_id, thread_id, user_input):
    core_method = 'chatnext_core.clients.ai_assistant_client.send_message'
    payload = {
        'assistant_id': assistant_id,
        'thread_id': thread_id,
        'user_input': user_input
    }
    response = send_authed_core_request(payload, "POST", core_method)
    return response.json().get('message')


def create_thread():
    core_method = 'chatnext_core.clients.ai_assistant_client.create_thread'
    response = send_authed_core_request({}, "GET", core_method)
    return response.json().get('message')


def whatsapp_question_ai_qa_agent(action_node, variables):
    node_data = json.loads(action_node.data)
    assistant_id = node_data["assistant_id"]
    openai_thread_id = create_thread()

    task_name = variables["task_name"]
    workflow_name = variables["workflow_name"]
    variables["openai_thread_id"] = openai_thread_id
    message_body = node_data.get("first_message_to_send")
    if message_body:
        message_body = format_with_variables(message_body, variables)
    if message_body:
        ai_response = interact_with_ai(assistant_id, variables["openai_thread_id"], message_body)
        variables["last_ai_response"] = ai_response
        response_type = ai_response.get("type")
        if response_type == 'message':
            message_text = ai_response.get("content")
            if message_text:
                send_message(variables.get("contact_name"), message_text)
        else:
            raise Exception("Invalid response type received from AI assistant")
    create_new_task(workflow_name, action_node.id, action_node.id, task_name, status=task_states.AWAITING_TRIGGER)

    return {
        action_return_keys.result: {
            "openai_thread_id": openai_thread_id,
        },
        action_return_keys.skip_task_creation: True,
    }
