import frappe

from nextai.funnel.doctype.funnel_task import task_states
from nextai.funnel.doctype.funnel_task.funnel_task import queue_execute_pending_tasks
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task, update_task_status
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import get_next_action_nodes
from nextai.funnel.doctype.funnel_task.utils.update_workflow import update_workflow
from nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message import send_message


def is_valid_phone_number(phone_number):
    if phone_number.startswith("+"):
        phone_number = phone_number[1:]
    if len(phone_number) != 10 and len(phone_number) != 11 and len(phone_number) != 12:
        return False
    return phone_number.isdigit()


def whatsapp_question_mobile(action_node, task, whatsapp_message):
    node_data = frappe.parse_json(action_node.data)
    workflow_name = task.workflow
    workflow_doc = frappe.get_doc("Funnel Workflow", workflow_name)
    variables = frappe.parse_json(workflow_doc.variables)
    # check if valid answer
    message_body = whatsapp_message.message_body
    if is_valid_phone_number(message_body):
        connected_nodes = get_next_action_nodes(action_node.id)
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

            variable_path_for_output = node_data.get("variable_path_for_output")
            if variable_path_for_output:
                variables[variable_path_for_output] = whatsapp_message.message_body

            update_workflow(workflow_name, variables)

            update_task_status(task, task_states.COMPLETED, whatsapp_message.message_body)
            for next_node in connected_nodes:
                create_new_task(workflow_name, next_node.id, action_node.id, task.name)
            queue_execute_pending_tasks()
    else:
        reply_if_wrong_option_received = node_data.get("reply_if_wrong_option_received")
        if reply_if_wrong_option_received:
            send_message(variables.get("contact_name"), reply_if_wrong_option_received)
            update_task_status(task, task_states.AWAITING_TRIGGER, {
                "message": "Invalid phone received. waiting for valid option."
            })
