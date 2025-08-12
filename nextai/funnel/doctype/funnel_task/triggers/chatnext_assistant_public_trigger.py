import json
import uuid

import frappe
from nextai.funnel.doctype.funnel.funnel_user import get_funnel_user_id
from nextai.funnel.doctype.funnel_task.assistant_api import get_chatnext_assistant_public_trigger_list
from nextai.funnel.doctype.funnel_task.funnel_task import queue_execute_pending_tasks
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task
from nextai.funnel.doctype.funnel_task.utils.extract_data_from_text import extract_data_from_text
from nextai.funnel.doctype.funnel_task.utils.find_best_text_match import find_best_text_match
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import (
    get_action_nodes_from_trigger,
)

cna_conversation_doctype = "CNA Conversation"


# nextai.funnel.doctype.funnel_task.triggers.chatnext_assistant_public_trigger.link_trigger
@frappe.whitelist(allow_guest=True)
def link_trigger(
    trigger_id,
):
    user_id = frappe.session.user

    if not frappe.db.exists(
            "CN Link Funnel Trigger", {"assistant_trigger_id": trigger_id}
    ):
        session_id = str(uuid.uuid4())
        conversation = frappe.get_doc(
            {
                "doctype": cna_conversation_doctype,
                "status": "default",
                "user": user_id,
                "session": session_id,
                "id": str(uuid.uuid4()),
                "author": "Bot",
                "message_type": "Text",
                "message": "This is a invalid link",
            }
        )
        conversation.insert(ignore_permissions=True)
        return {"session": session_id}
    trigger_link_doc = frappe.get_doc(
        "CN Link Funnel Trigger", {"assistant_trigger_id": trigger_id}
    )
    is_executable = (
            trigger_link_doc.multiple_usage or trigger_link_doc.execution_count == 0
    )
    if not is_executable:
        session_id = str(uuid.uuid4())
        conversation = frappe.get_doc(
            {
                "doctype": cna_conversation_doctype,
                "status": "default",
                "user": user_id,
                "session": session_id,
                "id": str(uuid.uuid4()),
                "author": "Bot",
                "message_type": "Text",
                "message": "You cannot used this link more than once. This link is already used",
            }
        )
        conversation.insert(ignore_permissions=True)
        return {"session": session_id}

    variables = json.loads(trigger_link_doc.get("variables", "{}") or "{}")
    trigger_definition_doc = frappe.get_doc(
        "Funnel Definition", trigger_link_doc.funnel_definition
    )

    session_id = str(uuid.uuid4())
    variables = {
        "event": "chatnext_trigger",
        "session_id": session_id,
        "user_id": user_id,
        "trigger_user_id": user_id,
        **variables,
    }
    workflow = frappe.get_doc(
        {
            "doctype": "Funnel Workflow",
            "funnel": trigger_definition_doc.parent,
            "variables": json.dumps(variables, default=str),
        }
    )
    workflow.insert(ignore_permissions=True)
    workflow.reload()

    conversation = frappe.get_doc(
        {
            "doctype": cna_conversation_doctype,
            "status": "default",
            "user": user_id,
            "session": session_id,
            "id": str(uuid.uuid4()),
            "author": "Bot",
            "message_type": "Loader",
            "message": "Loading...",
        }
    )
    conversation.insert(ignore_permissions=True)

    trigger_link_doc.execution_count = trigger_link_doc.execution_count + 1
    trigger_link_doc.save(ignore_permissions=True)

    actions = get_action_nodes_from_trigger(trigger_definition_doc.id)
    for action_node in actions:
        create_new_task(
            workflow.name,
            action_node.id,
            trigger_definition_doc.id,
            "",
            task_info={
                "trigger": "chatnext_trigger",
            },
        )
    queue_execute_pending_tasks()

    return {"session": session_id}


# nextai.funnel.doctype.funnel_task.triggers.chatnext_assistant_public_trigger.trigger
@frappe.whitelist(allow_guest=True)
def trigger(
    definition_name,
    variables=None,
    previous_session=None,
):
    variables = variables or {}
    user_id = frappe.session.user

    trigger_definition_doc = frappe.get_doc(
        "Funnel Definition", definition_name
    )

    session_id = previous_session or str(uuid.uuid4())
    variables = {
        "event": "chatnext_trigger",
        "session_id": session_id,
        "user_id": user_id,
        "trigger_user_id": user_id,
        **variables,
    }
    workflow = frappe.get_doc(
        {
            "doctype": "Funnel Workflow",
            "funnel": trigger_definition_doc.parent,
            "variables": json.dumps(variables, default=str),
        }
    )
    workflow.insert(ignore_permissions=True)
    workflow.reload()

    conversation = frappe.get_doc(
        {
            "doctype": cna_conversation_doctype,
            "status": "default",
            "user": user_id,
            "session": session_id,
            "id": str(uuid.uuid4()),
            "author": "Bot",
            "message_type": "Loader",
            "message": "Loading...",
        }
    )
    conversation.insert(ignore_permissions=True)

    actions = get_action_nodes_from_trigger(trigger_definition_doc.id)
    for action_node in actions:
        create_new_task(
            workflow.name,
            action_node.id,
            trigger_definition_doc.id,
            "",
            task_info={
                "trigger": "chatnext_trigger",
            },
        )
    queue_execute_pending_tasks()

    return {"session": session_id}


def create_conversation_async(function_args):
    message = function_args["message"]
    previous_session_id = function_args["previous_session_id"]
    user_id = function_args["user_id"]
    session_id = function_args["session_id"]

    frappe.session.user = user_id

    executable_triggers = get_chatnext_assistant_public_trigger_list()

    trigger_commands = [
        {"command": t.name_of_action, "definition": t}
        for t in executable_triggers
    ]
    frappe.session.user = get_funnel_user_id()
    best_suitable_command = find_best_text_match(
        [t["command"] for t in trigger_commands], message
    )
    frappe.session.user = user_id
    if best_suitable_command:
        best_suitable_trigger_definition = [
            t["definition"]
            for t in trigger_commands
            if best_suitable_command.strip().lower() == t["command"].strip().lower()
        ]
        if len(best_suitable_trigger_definition) > 0:
            published_funnel = frappe.get_doc(
                "Funnel Published", best_suitable_trigger_definition[0].parent
            )
            funnel = frappe.get_doc("Funnel", published_funnel.funnel)
            frappe.session.user = get_funnel_user_id()
            extracted_data_string = extract_data_from_text(
                message, best_suitable_command, funnel.assistant_form_fields
            )
            frappe.session.user = user_id
            extracted_session_data = {}
            if previous_session_id:
                pwf_data = {"session_id": previous_session_id, "user_id": user_id}
                previous_workflows = frappe.db.sql(
                    """
                        SELECT
                            name, status, variables
                        FROM
                            `tabFunnel Workflow`
                        WHERE
                            JSON_UNQUOTE(JSON_EXTRACT(`variables`, '$.session_id')) = %(session_id)s and
                            JSON_UNQUOTE(JSON_EXTRACT(`variables`, '$.user_id')) = %(user_id)s
                        order by creation desc
                        limit 1
                    """,
                    values=pwf_data,
                    as_dict=1,
                )
                for previous_workflow in previous_workflows:
                    workflow_variables = json.loads(previous_workflow.variables)
                    if "common_assistant_prefill_data" in workflow_variables:
                        extracted_session_data = {
                            **extracted_session_data,
                            **workflow_variables["common_assistant_prefill_data"],
                        }
            extracted_data = json.loads(extracted_data_string)
            common_assistant_prefill_data = {**extracted_session_data, **extracted_data}
            variables = {
                "common_assistant_prefill_data": common_assistant_prefill_data,
            }

            return trigger(
                best_suitable_trigger_definition[0].name,
                variables,
                previous_session_id
            )

    conversation = frappe.get_doc(
        {
            "doctype": cna_conversation_doctype,
            "status": "default",
            "user": user_id,
            "session": session_id,
            "id": str(uuid.uuid4()),
            "author": "Bot",
            "message_type": "Text",
            "message": "Could not understand, please try again with different query",
        }
    )
    conversation.insert(ignore_permissions=True)


# nextai.funnel.doctype.funnel_task.triggers.chatnext_assistant_public_trigger.create_new_conversation
@frappe.whitelist(allow_guest=True)
def create_new_conversation(
    message: str,
    previous_session_id: str = None,
):
    # show error message to user
    session_id = previous_session_id or str(uuid.uuid4())
    user_id = frappe.session.user

    # create conversation
    conversation = frappe.get_doc(
        {
            "doctype": cna_conversation_doctype,
            "status": "default",
            "user": user_id,
            "session": session_id,
            "id": str(uuid.uuid4()),
            "author": "User",
            "message_type": "Text",
            "message": message,
        }
    )
    conversation.insert(ignore_permissions=True)

    # create conversation
    conversation = frappe.get_doc(
        {
            "doctype": cna_conversation_doctype,
            "status": "default",
            "user": user_id,
            "session": session_id,
            "id": str(uuid.uuid4()),
            "author": "Bot",
            "message_type": "Loader",
            "message": "Loading...",
        }
    )
    conversation.insert(ignore_permissions=True)

    frappe.db.commit()

    async_function_args = {
        "message": message,
        "previous_session_id": previous_session_id,
        "user_id": user_id,
        "session_id": session_id,
    }

    frappe.enqueue(
        "nextai.funnel.doctype.funnel_task.triggers.chatnext_assistant_public_trigger.create_conversation_async",
        function_args=async_function_args,
    )
    # print(create_conversation_async(async_function_args))

    return {"session": session_id}
