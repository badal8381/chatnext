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


def check_user_permissions(user_data):
    user_id = frappe.session.user
    # Check if the user exists
    is_user = frappe.db.exists('User', user_data)
    
    if is_user:
        # If the user exists, check if the session user matches the user_data
        if user_data == user_id:
            return True
    else:
        # Check if the session user has the required role
        required_role = user_data 
        user_roles = frappe.get_roles(user_id)
        
        if required_role in user_roles:
            return True

@frappe.whitelist()
def get_permited_multi_actions(doctype, docname):
    # fetch only the funnel actions this doctype , docname and user or role
    funnel_actions_list = frappe.get_all("CN Doc Funnel Actions", filters={'status': 'pending', 'doc_type':doctype, 'doc_name':docname}, fields=["*"])

    for actions in funnel_actions_list :
        if check_user_permissions(actions.user_role) :
            return actions

@frappe.whitelist()
def get_doctype_list():
    funnel_actions_list = frappe.get_all("CN Doc Funnel Actions", fields=['doc_type'])
    actions_visible_doctypes = [ a.doc_type for a in funnel_actions_list ]
    return list(set(actions_visible_doctypes))
    # return funnel_actions_list

@frappe.whitelist()
def select_event_from_options(selected_option, data):
    data = json.loads(data)
    user_id = frappe.session.user
    doc = frappe.get_doc("CN Doc Funnel Actions", data["name"])
    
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
    if  len(actions) > 0 and doc.open_chatnext_assistant:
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


