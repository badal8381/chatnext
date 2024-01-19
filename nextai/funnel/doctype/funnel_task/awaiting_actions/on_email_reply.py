import frappe

from nextai.funnel.doctype.funnel_task import task_states
from nextai.funnel.doctype.funnel_task.funnel_task import queue_execute_pending_tasks
from nextai.funnel.doctype.funnel_task.utils.create_update_task import update_task_status, create_new_task
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import get_next_action_nodes


def on_email_reply(action_node, task, email_data, variables):
    # save answer in workflow variables
    node_data = frappe.parse_json(action_node.data)
    workflow_name = task.workflow

    variables["last_email_doc_name"] = email_data.get("name")
    variables["last_email_data"] = email_data

    variable_path_for_output = node_data.get("variable_path_for_output")
    if variable_path_for_output:
        variables[variable_path_for_output] = email_data

    # update task status
    update_task_status(task, task_states.COMPLETED, email_data)

    # create new task
    next_action_nodes = get_next_action_nodes(action_node.id)
    for next_node in next_action_nodes:
        create_new_task(workflow_name, next_node.id, action_node.id, task.name)
    queue_execute_pending_tasks()
