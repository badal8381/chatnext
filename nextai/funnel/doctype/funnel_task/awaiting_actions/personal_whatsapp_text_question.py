import frappe

from nextai.funnel.doctype.funnel_task import task_states
from nextai.funnel.doctype.funnel_task.funnel_task import queue_execute_pending_tasks
from nextai.funnel.doctype.funnel_task.utils.create_update_task import (
    update_task_status,
    create_new_task,
)
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import (
    get_next_action_nodes,
)


def personal_whatsapp_text_question(action_node, variables, task, whatsapp_message):
    node_data = frappe.parse_json(action_node.data)
    workflow_name = task.workflow

    connected_nodes = get_next_action_nodes(action_node.id)
    if len(connected_nodes):
        # save answer in workflow variables
        answer_key = node_data.answer_key
        personal_whatsapp_answers = variables.get("personal_whatsapp_answers") or {}
        personal_whatsapp_answers[answer_key] = whatsapp_message.body
        variables["personal_whatsapp_answers"] = personal_whatsapp_answers
        variables["last_message"] = whatsapp_message.body
        variables["message_id"] = whatsapp_message.message_id

        variable_path_for_output = node_data.get("variable_path_for_output")
        if variable_path_for_output:
            variables[variable_path_for_output] = whatsapp_message.body

        update_task_status(task, task_states.COMPLETED, whatsapp_message.body)
        for next_node in connected_nodes:
            create_new_task(workflow_name, next_node.id, action_node.id, task.name)
        queue_execute_pending_tasks()
