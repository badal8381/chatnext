import json
import uuid

import frappe
from nextai.funnel.doctype.funnel_task import action_return_keys, task_states
from nextai.funnel.doctype.funnel_task.utils.create_update_task import (
    update_task_status,
)
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)


def get_form_json(action_data, variables):
    is_dynamic_form = action_data.get("is_dynamic_form")
    selected_form = action_data.get("selected_form")
    is_variable_form = action_data.get("is_variable_form")
    formio_variable = action_data.get("formio_variable")

    if is_variable_form and formio_variable:
        formio_data = variables[formio_variable]
    else:
        formio_data = (
            action_data.get("formio")
            if is_dynamic_form
            else frappe.get_value("Microapp Form Widget", selected_form, "custom_form_data")
        )
    if isinstance(formio_data, str):
        formio_data = json.loads(formio_data)
    return formio_data


def create_form_conversation(action_data, variables, user_id, session, on_submit=None, workflow_id=None, prefill_data=None, formio_data=None):
    formio_data = formio_data or get_form_json(action_data, variables)
    if isinstance(formio_data, str):
        formio_data = json.loads(formio_data)

    prefill_form_data = action_data.get("prefill_data")
    prefill_form_data = format_with_variables(prefill_form_data, variables)
    prefill_form_data = {
        **variables.get("common_assistant_prefill_data", {}),
        **(json.loads(prefill_form_data) if prefill_form_data else {}),
        **(prefill_data or {}),
    }

    conversation = frappe.get_doc(
        {
            "doctype": "CNA Conversation",
            "status": "pending",
            "user": user_id,
            "session": session,
            "id": str(uuid.uuid4()),
            "author": "Bot",
            "message_type": "Form",
            "workflow": workflow_id,
            "message": json.dumps(
                {
                    "form": formio_data,
                    "prefill_data": prefill_form_data,
                    'on_submit': on_submit
                },
                indent=2,
                default=str,
            ),
        }
    )
    conversation.insert()


def chatnext_assistant_form_question(action_node, variables):
    action_data = json.loads(action_node.data)

    session = variables.get("session_id")
    user_id = variables.get("user_id")

    create_form_conversation(action_data, variables, user_id, session)

    task_name = variables["task_name"]
    update_task_status(task_name, status=task_states.AWAITING_TRIGGER)

    return {
        action_return_keys.skip_task_creation: True,
        action_return_keys.skip_task_update: True,
    }
