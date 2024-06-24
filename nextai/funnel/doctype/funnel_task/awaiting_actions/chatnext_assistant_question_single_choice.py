import json

import frappe

from nextai.funnel.doctype.funnel_task import task_states
from nextai.funnel.doctype.funnel_task.funnel_task import queue_execute_pending_tasks
from nextai.funnel.doctype.funnel_task.utils.add_chatnext_assistant_message import (
    add_bot_message,
)
from nextai.funnel.doctype.funnel_task.utils.create_update_task import (
    update_task_status,
    create_new_task,
)
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import (
    get_next_action_nodes_with_source_handle_id,
)
from nextai.funnel.doctype.funnel_task.utils.update_workflow import update_workflow


def chatnext_assistant_question_single_choice(action_node, task, message, variables):
    node_data = json.loads(action_node.get("data"))
    available_options = [op.get("option") for op in node_data.get("options") or []]
    if message in available_options:
        workflow_name = task.workflow
        workflow_doc = frappe.get_doc("Funnel Workflow", workflow_name)
        variables = frappe.parse_json(workflow_doc.variables)
        answer_var = node_data["answer_var"]
        variables[answer_var] = message
        update_workflow(workflow_name, variables)
        update_task_status(task, task_states.COMPLETED, message)

        next_action_nodes = get_next_action_nodes_with_source_handle_id(
            action_node.id, message
        )
        for next_node in next_action_nodes:
            create_new_task(workflow_name, next_node.id, action_node.id, task.name)
        queue_execute_pending_tasks(True)
    else:
        reply_if_wrong_option_received = node_data.get("reply_if_wrong_option_received")
        if reply_if_wrong_option_received:
            user_id = variables.get("user_id")
            session_id = variables.get("session_id")
            add_bot_message(session_id, reply_if_wrong_option_received, user_id)
            update_task_status(
                task,
                task_states.AWAITING_TRIGGER,
                {
                    "error": "Invalid input",
                },
            )
