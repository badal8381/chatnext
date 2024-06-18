import json
import uuid

import frappe

from nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_assistant_form_question import (
    chatnext_assistant_form_question,
)
from nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_assistant_question_single_choice import (
    chatnext_assistant_question_single_choice,
)
from nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_assistant_text_question import (
    chatnext_assistant_text_question,
)
from nextai.funnel.doctype.funnel_task.funnel_task import (
    set_funnel_user,
    queue_execute_pending_tasks,
)
from nextai.funnel.doctype.funnel_task.utils.can_execute_funnel import can_execute
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import (
    get_action_nodes_from_trigger,
)


# nextai.funnel.doctype.funnel_task.triggers.chatnext_assistant_trigger.trigger
@frappe.whitelist()
def trigger(definition_name, variables=None):
    if variables is None:
        variables = {}

    session_id = str(uuid.uuid4())
    trigger_doc = frappe.get_doc("Funnel Definition", definition_name)
    published_funnel = frappe.get_doc("Funnel Published", trigger_doc.parent)

    if not can_execute(published_funnel.funnel):
        raise frappe.PermissionError(
            frappe._("You do not have permission to access this resource.")
        )

    user_id = frappe.session.user
    set_funnel_user()

    definition_data = json.loads(trigger_doc.data)
    page_type = definition_data.get("page_type")

    # validate variable
    if definition_data.get("doctype"):
        variables["doctype"] = definition_data.get("doctype")

    if page_type == "doctype" and not variables.get("docname"):
        raise frappe.ValidationError("Missing docname")

    if (
        page_type == "doctype"
        and "docname" in variables
        and "doctype" in definition_data
    ):
        docname = variables.get("docname")
        doctype = definition_data.get("doctype")
        doc = frappe.get_doc(doctype, docname)
        if doc:
            variables["doc"] = doc.as_dict()

    # create workflow
    workflow = frappe.get_doc(
        {
            "doctype": "Funnel Workflow",
            "funnel": trigger_doc.parent,
            "variables": json.dumps(
                {
                    "event": "chatnext_trigger",
                    "session_id": session_id,
                    "user_id": user_id,
                    "trigger_user_id": user_id,
                    **variables,
                },
                default=str,
            ),
        }
    )
    workflow.insert(ignore_permissions=True)
    workflow.reload()

    # create conversation
    conversation = frappe.get_doc(
        {
            "doctype": "CNA Conversation",
            "status": "default",
            "user": user_id,
            "session": session_id,
            "id": str(uuid.uuid4()),
            "author": "User",
            "message_type": "Trigger",
            "message": json.dumps(
                {
                    "name_of_action": definition_data.get("name_of_action"),
                    "page_type": definition_data.get("page_type"),
                    "definition": trigger_doc.name,
                    **variables,
                },
                default=str,
                indent=2,
            ),
        }
    )
    conversation.insert(ignore_permissions=True)

    # enqueue next actions
    actions = get_action_nodes_from_trigger(trigger_doc.id)
    for action_node in actions:
        create_new_task(
            workflow.name,
            action_node.id,
            trigger_doc.id,
            "",
            task_info={
                "trigger": "chatnext_trigger",
            },
        )
    queue_execute_pending_tasks()
    return {"session": session_id}


# nextai.funnel.doctype.funnel_task.triggers.chatnext_assistant_trigger.submit_form
@frappe.whitelist()
def submit_form(message_id, data):
    user_id = frappe.session.user
    set_funnel_user()

    form_conversation = frappe.get_doc(
        "CNA Conversation",
        {
            "id": message_id,
            "message_type": "Form",
            "user": user_id,
            "status": "pending",
        },
    )
    session_id = form_conversation.session

    # create conversation
    conversation = frappe.get_doc(
        {
            "doctype": "CNA Conversation",
            "status": "submitted",
            "user": user_id,
            "session": session_id,
            "id": str(uuid.uuid4()),
            "author": "User",
            "message_type": "Submission",
            "message": json.dumps(
                {"submission": data, "form_message_id": message_id},
                default=str,
                indent=2,
            ),
        }
    )
    conversation.insert(ignore_permissions=True)

    form_conversation.status = "submitted"
    form_conversation.message = json.dumps(
        {
            **json.loads(form_conversation.message),
            "submission_data": data,
            "submission_message_id": conversation.id,
        },
        default=str,
        indent=2,
    )
    form_conversation.save(ignore_permissions=True)

    frappe.db.commit()

    chatnext_assistant_form_question(session_id, data)
    return True


# nextai.funnel.doctype.funnel_task.triggers.chatnext_assistant_trigger.add_user_message
@frappe.whitelist()
def add_user_message(session_id: str, message: str):
    user_id = frappe.session.user
    set_funnel_user()

    if not frappe.db.exists(
        "CNA Conversation", {"session": session_id, "user": user_id}
    ):
        raise frappe.ValidationError("Conversation not found")

    # create conversation
    conversation = frappe.get_doc(
        {
            "doctype": "CNA Conversation",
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
    frappe.db.commit()

    chatnext_assistant_text_question(session_id, message, user_id)
    chatnext_assistant_question_single_choice(session_id, message, user_id)
    return True


# nextai.funnel.doctype.funnel_task.triggers.chatnext_assistant_trigger.create_new_conversation
@frappe.whitelist()
def create_new_conversation(message: str):
    user_id = frappe.session.user
    set_funnel_user()

    session_id = str(uuid.uuid4())
    # create conversation
    conversation = frappe.get_doc(
        {
            "doctype": "CNA Conversation",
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
    frappe.db.commit()

    chatnext_assistant_text_question(session_id, message, user_id)
    return {"session": session_id}


# nextai.funnel.doctype.funnel_task.triggers.chatnext_assistant_trigger.on_complete_ui_action
@frappe.whitelist()
def on_complete_ui_action(message_id: str):
    user_id = frappe.session.user
    set_funnel_user()
    ui_action_conversation = frappe.get_doc(
        "CNA Conversation",
        {
            "id": message_id,
            "message_type": "UI Action",
            "user": user_id,
            "status": "pending",
        },
    )
    ui_action_conversation.status = "executed"
    ui_action_conversation.save(ignore_permissions=True)
    return True
