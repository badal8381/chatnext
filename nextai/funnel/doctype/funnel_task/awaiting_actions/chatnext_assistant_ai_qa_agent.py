import frappe

from nextai.funnel.doctype.funnel_task import task_states
from nextai.funnel.doctype.funnel_task.actions.whatsapp_question_ai_qa_agent import (
    interact_with_ai,
)
from nextai.funnel.doctype.funnel_task.funnel_task import queue_execute_pending_tasks
from nextai.funnel.doctype.funnel_task.utils.add_chatnext_assistant_message import (
    add_bot_message,
)
from nextai.funnel.doctype.funnel_task.utils.create_update_task import (
    update_task_status,
    create_new_task,
)
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import (
    get_next_action_nodes,
)


def chatnext_assistant_ai_qa_agent(action_node, task, assistant_message, variables):
    node_data = frappe.parse_json(action_node.data)
    assistant_id = node_data["assistant_id"]
    workflow_name = task.workflow
    variables["last_user_message"] = assistant_message
    ai_response = interact_with_ai(
        assistant_id, variables["openai_thread_id"], assistant_message
    )
    variables["last_ai_response"] = ai_response
    response_type = ai_response.get("type")
    if response_type == "finish":
        variable_name = node_data.get("variable")
        function_args = ai_response.get("args")
        variables[variable_name] = function_args

        update_task_status(task, task_states.COMPLETED, assistant_message)

        # create new task
        next_action_nodes = get_next_action_nodes(action_node.id)
        for next_node in next_action_nodes:
            create_new_task(workflow_name, next_node.id, action_node.id, task.name)
        if len(next_action_nodes):
            queue_execute_pending_tasks()
    else:
        message_text = ai_response.get("content")
        if message_text:
            user_id = variables.get("user_id")
            session_id = variables.get("session_id")
            add_bot_message(session_id, message_text, user_id, "pending")
