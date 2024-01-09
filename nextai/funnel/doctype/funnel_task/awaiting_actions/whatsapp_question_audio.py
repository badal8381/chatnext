import frappe

from nextai.funnel.doctype.funnel_task import task_states
from nextai.funnel.doctype.funnel_task.funnel_task import queue_execute_pending_tasks
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task, update_task_status
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import get_next_action_nodes
from nextai.funnel.doctype.funnel_task.utils.update_workflow import update_workflow
from nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message import send_message


def has_audio(whatsapp_doc):
    if not whatsapp_doc.media_id:
        return False
    if not whatsapp_doc.media_file:
        whatsapp_doc.download_media()
        whatsapp_doc.reload()
    if not whatsapp_doc.media_file:
        raise Exception("Cannot download media")
    if not whatsapp_doc.media_mime_type:
        return False
    if not whatsapp_doc.media_mime_type.startswith("audio/"):
        return False
    return True


def whatsapp_question_audio(action_node, task, whatsapp_message):
    node_data = frappe.parse_json(action_node.data)
    workflow_name = task.workflow
    workflow_doc = frappe.get_doc("Funnel Workflow", workflow_name)
    variables = frappe.parse_json(workflow_doc.variables)
    whatsapp_doc = frappe.get_doc("WhatsApp Message", whatsapp_message.name)

    if has_audio(whatsapp_doc):
        connected_nodes = get_next_action_nodes(action_node.id)
        if len(connected_nodes):
            # save answer in workflow variables
            answer_key = node_data.answer_key
            whatsapp_answers = variables.get("whatsapp_answers") or {}
            whatsapp_answers[answer_key] = whatsapp_doc.media_file
            variables["whatsapp_answers"] = whatsapp_answers
            whatsapp_answer_docs = variables.get("whatsapp_answer_docs") or {}
            whatsapp_answer_docs[answer_key] = whatsapp_message.name
            variables["whatsapp_answer_docs"] = whatsapp_answer_docs
            variables["last_whatsapp_message"] = whatsapp_doc.media_file

            variable_path_for_output = node_data.get("variable_path_for_output")
            if variable_path_for_output:
                variables[variable_path_for_output] = whatsapp_doc.media_file

            update_workflow(workflow_name, variables)

            update_task_status(task, task_states.COMPLETED, whatsapp_doc.media_file)
            for next_node in connected_nodes:
                create_new_task(workflow_name, next_node.id, action_node.id, task.name)
            queue_execute_pending_tasks()
    else:
        reply_if_wrong_option_received = node_data.get("reply_if_wrong_option_received")
        if reply_if_wrong_option_received:
            send_message(variables.get("contact_name"), reply_if_wrong_option_received)
            update_task_status(task, task_states.AWAITING_TRIGGER, {
                "message": "Invalid file received. Waiting for a valid option."
            })
