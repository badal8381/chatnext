import json
import uuid

import frappe

from nextai.funnel.doctype.funnel_task import task_states
from nextai.funnel.doctype.funnel_task.funnel_task import (
    queue_execute_pending_tasks,
    set_funnel_user,
    create_new_task,
)
from nextai.funnel.doctype.funnel_task.utils.create_update_task import (
    update_task_status,
)
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import (
    get_next_action_nodes_with_source_handle_id,
)



def check_user_permissions(user_data, user_id):

    # Check if the user exists
    is_user = frappe.db.exists('User', user_data)
    
    if is_user:
        # If the user exists, check if the session user matches the user_data
        if user_data != user_id:
            raise frappe.PermissionError(
                frappe._(f"You don't have permissions.")
            )
    else:
        # Check if the session user has the required role
        required_role = user_data  # Assuming doc.user contains the role name when it is not an email
        user_roles = frappe.get_roles(user_id)
        
        if required_role not in user_roles:
            raise frappe.PermissionError(
                frappe._(f"You don't have the required role: {required_role}. Logged in as {user_id}.")
            )


# nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_assistant_document_approval.approve_reject
@frappe.whitelist()
def select_event_from_options(selected_option, data):
    data = json.loads(data)
    
    user_id = frappe.session.user
   
    doc = frappe.get_doc("CN Doc Funnel Actions", data["name"])
    user_data = doc.user
    check_user_permissions(user_data, user_id)
    
    doc.status = "completed"
    doc.save(ignore_permissions=True)

    funnel_task = frappe.get_doc("Funnel Task", doc.task)
    set_funnel_user()
    actions = get_next_action_nodes_with_source_handle_id(funnel_task.target_node_id, selected_option)

    update_task_status(
        funnel_task.name,
        task_states.COMPLETED,
        f"{doc.doc_type}({doc.doc_name}) {doc.status} by {user_id}",
    )
    funnel_workflow = frappe.get_doc("Funnel Workflow", funnel_task.workflow)
    workflow_variables = json.loads(funnel_workflow.variables)
    session_id = None
    if len(actions) > 0:
        session_id = workflow_variables.get("session_id") or str(uuid.uuid4())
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
    funnel_workflow.variables = json.dumps(
        {
            **workflow_variables,
            "event": "chatnext_trigger",
            "session_id": session_id,
            "user_id": user_id,
            "trigger_user_id": user_id,
        }
    )
    funnel_workflow.save(ignore_permissions=True)
    for action_node in actions:
        create_new_task(
            funnel_task.workflow, action_node.id, funnel_task.target_node_id, ""
        )
    queue_execute_pending_tasks()
    return {"session": session_id}


