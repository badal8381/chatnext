import frappe

from nextai.funnel.doctype.funnel_task import task_states
from nextai.funnel.doctype.funnel_task.funnel_task import queue_execute_pending_tasks
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task, update_task_status
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import get_next_action_nodes_with_source_handle_id
from nextai.funnel.doctype.funnel_task.utils.update_workflow import update_workflow
from nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message import send_message


def whatsapp_question_boolean(action_node, task, whatsapp_message):
    node_data = frappe.parse_json(action_node.data)
    workflow_name = task.workflow
    workflow_doc = frappe.get_doc("Funnel Workflow", workflow_name)
    variables = frappe.parse_json(workflow_doc.variables)

    yes_field = node_data.get("yes_field")
    no_field = node_data.get("no_field")

    # check if valid answer
    message_body = whatsapp_message.message_body
    available_options = [yes_field, no_field]
    if message_body in available_options:
        connected_nodes = get_next_action_nodes_with_source_handle_id(
            action_node.id, message_body)
        if len(connected_nodes):
            # save answer in workflow variables
            answer_key = node_data.answer_key
            whatsapp_answers = variables.get("whatsapp_answers") or {}
            whatsapp_answers[answer_key] = whatsapp_message.message_body
            variables["whatsapp_answers"] = whatsapp_answers
            whatsapp_answer_docs = variables.get("whatsapp_answer_docs") or {}
            whatsapp_answer_docs[answer_key] = whatsapp_message.name
            variables["whatsapp_answer_docs"] = whatsapp_answer_docs
            variables["last_whatsapp_message"] = whatsapp_message.message_body

            variable_path_for_output = node_data.get(
                "variable_path_for_output")
            if variable_path_for_output:
                variables[variable_path_for_output] = whatsapp_message.message_body

            update_workflow(workflow_name, variables)

            for next_node in connected_nodes:
                create_new_task(workflow_name, next_node.id,
                                action_node.id, task.name)
            queue_execute_pending_tasks()
        update_task_status(task, task_states.COMPLETED,
                           whatsapp_message.message_body)
    else:
        reply_if_wrong_option_received = node_data.get(
            "reply_if_wrong_option_received")
        if reply_if_wrong_option_received:
            send_message(variables.get("contact_name"),
                         reply_if_wrong_option_received)
            update_task_status(task, task_states.AWAITING_TRIGGER, {
                "message": "Invalid option received. waiting for valid option."
            })
