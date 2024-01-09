import frappe

from nextai.funnel.doctype.funnel_task import task_states
from nextai.funnel.doctype.funnel_task.funnel_task import queue_execute_pending_tasks
from nextai.funnel.doctype.funnel_task.utils.create_update_task import update_task_status, create_new_task
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import get_next_action_nodes
from nextai.funnel.doctype.funnel_task.utils.update_workflow import update_workflow


def on_whatsapp_reply(action_node, task, whatsapp_message):
    # save answer in workflow variables
    node_data = frappe.parse_json(action_node.data)
    answer_key = node_data.answer_key
    workflow_name = task.workflow
    workflow_doc = frappe.get_doc("Funnel Workflow", workflow_name)
    variables = frappe.parse_json(workflow_doc.variables)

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

    # update task status
    update_task_status(task, task_states.COMPLETED, whatsapp_message.message_body)

    # create new task
    next_action_nodes = get_next_action_nodes(action_node.id)
    for next_node in next_action_nodes:
        create_new_task(workflow_name, next_node.id, action_node.id, task.name)
    queue_execute_pending_tasks()
