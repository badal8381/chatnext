import json
import uuid

import frappe

from nextai.funnel.doctype.funnel_task.funnel_task import queue_execute_pending_tasks
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import (
    get_action_nodes_from_trigger,
)

cna_conversation_doctype = "CNA Conversation"


# nextai.funnel.doctype.funnel_task.triggers.chatnext_assistant_public_trigger.trigger
@frappe.whitelist(allow_guest=True)
def trigger(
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
