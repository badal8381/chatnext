import json
import traceback

import frappe

from nextai.funnel.doctype.funnel_task import task_states, node_names
from nextai.funnel.doctype.funnel_task.funnel_task import queue_execute_pending_tasks
from nextai.funnel.doctype.funnel_task.utils.add_chatnext_assistant_message import (
    add_bot_message,
)
from nextai.funnel.doctype.funnel_task.utils.create_update_task import (
    update_task_status,
    create_new_task,
)
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import (
    get_action_node_from_id,
    get_next_action_nodes,
)
from nextai.funnel.doctype.funnel_task.utils.update_workflow import update_workflow
from nextai.funnel.doctype.funnel_task.utils.validate_input import is_valid_input


def get_awaiting_assistant_text_question_tasks(session_id, order_by="creation", desc=1):
    values = {
        "session_id": session_id,
        "execution_status": task_states.AWAITING_TRIGGER,
        "order_by": order_by,
        "desc": "desc" if desc else "",
    }
    nodes = frappe.db.sql(
        """
      SELECT
            *
        FROM
            `tabFunnel Task`
        WHERE
            execution_status =  %(execution_status)s and
            workflow in (
                SELECT
                    name
                FROM
                    `tabFunnel Workflow`
                WHERE
                    JSON_UNQUOTE(JSON_EXTRACT(`variables`, '$.session_id')) = %(session_id)s
            )
        ORDER BY 
            %(order_by)s %(desc)s
    """,
        values=values,
        as_dict=1,
    )
    return nodes


def chatnext_assistant_text_question(session_id, message, user_id):
    awaiting_tasks = get_awaiting_assistant_text_question_tasks(session_id)
    has_awaiting_task = False
    if len(awaiting_tasks):
        for task in awaiting_tasks:
            # this would execute only once
            no_matched_action = False
            try:
                action_node = get_action_node_from_id(task.target_node_id)[0]
                node_data = json.loads(action_node.get("data"))

                is_validate_answer = False
                if "validate_answer" in node_data:
                    is_validate_answer = node_data["validate_answer"]
                if "validation_type" in node_data:
                    validation_type = node_data["validation_type"]

                if (
                    is_validate_answer
                    and validation_type
                    and not is_valid_input(message, validation_type)
                ):
                    error_reply = node_data["reply_if_wrong_option_received"]
                    if error_reply:
                        add_bot_message(session_id, error_reply, user_id)
                        update_task_status(
                            task,
                            task_states.AWAITING_TRIGGER,
                            {
                                "error": "Invalid input",
                            },
                        )
                    break

                else:
                    if action_node.type == node_names.chatnext_assistant_text_question:
                        has_awaiting_task = True
                        workflow_name = task.workflow
                        workflow_doc = frappe.get_doc("Funnel Workflow", workflow_name)
                        variables = frappe.parse_json(workflow_doc.variables)
                        answer_var = node_data["answer_var"]
                        variables[answer_var] = message

                        update_workflow(workflow_name, variables)
                        update_task_status(task, task_states.COMPLETED, message)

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
    if not has_awaiting_task:
        # no pending message found can initiate new sub-conversation to a new conversation
        pass
