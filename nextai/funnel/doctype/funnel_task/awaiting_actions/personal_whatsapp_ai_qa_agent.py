import frappe

from nextai.funnel.doctype.funnel_task import task_states
from nextai.funnel.doctype.funnel_task.actions.personal_whatsapp_ai_qa_agent import (
    get_contact_id,
)
from nextai.funnel.doctype.funnel_task.chat_agent_apis import interact_with_ai
from nextai.funnel.doctype.funnel_task.funnel_task import queue_execute_pending_tasks, set_funnel_user
from nextai.funnel.doctype.funnel_task.utils.create_update_task import (
    update_task_status,
    create_new_task,
)
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import (
    get_next_action_nodes,
)
from nextai.personal_whatsapp_integration.doctype.cn_pw_whatsapp_message.cn_pw_whatsapp_message import (
    send_personal_whatsapp_message,
)


def personal_whatsapp_ai_qa_agent(action_node, variables, task, whatsapp_message):
    user_id = frappe.session.user
    set_funnel_user()
    node_data = frappe.parse_json(action_node.data)
    assistant_id = node_data["assistant_id"]
    workflow_name = task.workflow
    variables["last_message"] = whatsapp_message.body
    ai_response = interact_with_ai(
        assistant_id, variables["openai_thread_id"], whatsapp_message.body
    )
    variables["last_ai_response"] = ai_response
    response_type = ai_response.get("type")
    if response_type == "finish":
        variable_name = node_data.get("variable")
        function_args = ai_response.get("args")
        variables[variable_name] = function_args

        update_task_status(task, task_states.COMPLETED, whatsapp_message.body)

        # create new task
        next_action_nodes = get_next_action_nodes(action_node.id)
        for next_node in next_action_nodes:
            create_new_task(workflow_name, next_node.id, action_node.id, task.name)
        if len(next_action_nodes):
            queue_execute_pending_tasks()
    else:
        message_text = ai_response.get("content")
        if message_text:
            session_id = node_data["session_id"]
            session_id = format_with_variables(session_id, variables)
            contact_id = get_contact_id(node_data, variables)
            send_personal_whatsapp_message(contact_id, session_id, message_text)

    frappe.session.user = user_id
