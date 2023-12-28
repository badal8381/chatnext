import frappe

from nextai.funnel.doctype.funnel_task import task_states
from nextai.funnel.doctype.funnel_task.actions.whatsapp_question_ai_qa_agent import interact_with_ai
from nextai.funnel.doctype.funnel_task.funnel_task import queue_execute_pending_tasks
from nextai.funnel.doctype.funnel_task.utils.create_update_task import update_task_status, create_new_task
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import get_next_action_nodes
from nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message import send_message


def whatsapp_question_ai_qa_agent(action_node, task, whatsapp_message):
    node_data = frappe.parse_json(action_node.data)
    assistant_id = node_data["assistant_id"]
    workflow_name = task.workflow
    workflow_doc = frappe.get_doc("Funnel Workflow", workflow_name)
    variables = frappe.parse_json(workflow_doc.variables)
    message_body = whatsapp_message.message_body
    variables["last_whatsapp_message"] = message_body
    ai_response = interact_with_ai(assistant_id, variables["openai_thread_id"], message_body)
    variables["last_ai_response"] = ai_response
    response_type = ai_response.get("type")
    if response_type == 'finish':
        variable_name = node_data.get("variable")
        function_args = ai_response.get("args")
        variables[variable_name] = function_args
        workflow_doc.variables = frappe.as_json(variables)
        workflow_doc.save(ignore_permissions=True)
        update_task_status(task, task_states.COMPLETED, whatsapp_message.message_body)

        # create new task
        next_action_nodes = get_next_action_nodes(action_node.id)
        for next_node in next_action_nodes:
            create_new_task(workflow_name, next_node.id, action_node.id, task.name)
        queue_execute_pending_tasks()
    else:
        message_text = ai_response.get("content")
        if message_text:
            send_message(variables.get("contact_name"), message_text)
        workflow_doc.variables = frappe.as_json(variables)
        workflow_doc.save(ignore_permissions=True)
