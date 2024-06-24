import json
import traceback

import frappe

from nextai.funnel.doctype.funnel_task import task_states, node_names
from nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_assistant_text_question import (
    get_awaiting_assistant_tasks,
)
from nextai.funnel.doctype.funnel_task.funnel_task import queue_execute_pending_tasks
from nextai.funnel.doctype.funnel_task.utils.create_update_task import (
    update_task_status,
    create_new_task,
)
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import (
    get_action_node_from_id,
    get_next_action_nodes,
)
from nextai.funnel.doctype.funnel_task.utils.update_workflow import update_workflow


def chatnext_assistant_form_question(session_id, data):
    awaiting_tasks = get_awaiting_assistant_tasks(
        session_id, [node_names.chatnext_assistant_form_question]
    )
    if len(awaiting_tasks):
        for task in awaiting_tasks:
            # this would execute only once
            no_matched_action = False
            try:
                action_node = get_action_node_from_id(task.target_node_id)[0]
                if action_node.type == node_names.chatnext_assistant_form_question:
                    workflow_name = task.workflow
                    workflow_doc = frappe.get_doc("Funnel Workflow", workflow_name)
                    variables = frappe.parse_json(workflow_doc.variables)
                    node_data = json.loads(action_node.get("data"))
                    answer_var = node_data["answer_var"]
                    variables[answer_var] = data
                    update_workflow(workflow_name, variables)
                    update_task_status(task, task_states.COMPLETED, data)

                    next_action_nodes = get_next_action_nodes(action_node.id)
                    for next_node in next_action_nodes:
                        create_new_task(
                            workflow_name, next_node.id, action_node.id, task.name
                        )
                    queue_execute_pending_tasks(True)
                else:
                    no_matched_action = True
            except Exception as e:
                exec_trace = traceback.format_exc()
                stack_trace = traceback.format_stack()
                update_task_status(
                    task,
                    task_states.FAILED,
                    {
                        "error": str(e),
                        "exec_trace": exec_trace,
                        "stack_trace": stack_trace,
                    },
                )
            if not no_matched_action:
                break
