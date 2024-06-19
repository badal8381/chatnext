import json
import uuid
import frappe

from nextai.funnel.doctype.funnel_task.funnel_task import (
    queue_execute_pending_tasks,
    set_funnel_user,
    create_new_task,
)
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import (
    get_action_nodes_from_trigger,
)


# nextai.funnel.doctype.funnel_task.triggers.on_submit_assistant_trigger.trigger
@frappe.whitelist()
def trigger(trigger_name, variables=None):
    if variables is None:
        variables = {}
    else:
        variables = json.loads(variables)

    user_id = frappe.session.user

    set_funnel_user()

    trigger_doc = frappe.get_doc("Funnel Definition", trigger_name)
    actions = get_action_nodes_from_trigger(trigger_doc.id)
    session_id = str(uuid.uuid4())

    variable_string = json.dumps(
        {
            "event": "chatnext_trigger",
            "trigger_user_id": user_id,
            "session_id": session_id,
            "user_id": user_id,
            **variables,
        },
        default=str,
    )

    workflow = frappe.get_doc(
        {
            "doctype": "Funnel Workflow",
            "funnel": trigger_doc.parent,
            "variables": variable_string,
        }
    )
    workflow.insert(ignore_permissions=True)
    workflow.reload()

    conversation = frappe.get_doc(
        {
            "doctype": "CNA Conversation",
            "status": "default",
            "user": user_id,
            "session": session_id,
            "id": str(uuid.uuid4()),
            "author": "Bot",
            "message_type": "Loader",
            "message": "Fetching data...",
        }
    )
    conversation.insert(ignore_permissions=True)

    for action_node in actions:
        create_new_task(workflow.name, action_node.id, trigger_doc.id, "")

    queue_execute_pending_tasks()

    return {"session": session_id}
