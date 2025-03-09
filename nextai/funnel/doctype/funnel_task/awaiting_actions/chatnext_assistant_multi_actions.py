import json
import uuid

import frappe
from nextai.utils import get_translated_doc_name
from nextai.funnel.doctype.funnel.funnel_user import funnel_user_id
from nextai.funnel.doctype.funnel_task import task_states
from nextai.funnel.doctype.funnel_task.actions.chatnext_assistant_form_question import create_form_conversation
from nextai.funnel.doctype.funnel_task.funnel_task import (
    queue_execute_pending_tasks,
    set_funnel_user,
    create_new_task,
)
from nextai.funnel.doctype.funnel_task.utils.create_update_task import (
    update_task_status,
)
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import (
    get_next_action_nodes_with_source_handle_id, get_node_from_id,
)


def restrict_modification_on_approval_pending(doc, event):
    user_id = frappe.session.user
    # allow administrator and funnel user only to update always
    if user_id == 'Administrator' or user_id == funnel_user_id:
        return

    funnel_actions_list = []
    try:
        funnel_actions_list = frappe.get_all(
            "CN Doc Funnel Actions",
            filters={'status': 'pending', 'doc_type': doc.doctype, 'doc_name': doc.name},
            fields=["*"],
            order_by="creation"
        )
    except:
        pass
    if not len(funnel_actions_list):
        return
    for action in funnel_actions_list:
        if is_executable_by_current_user(action.user_role):
            return

    frappe.throw("You cannot update this document")


def is_executable_by_current_user(user_data):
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
    return False


@frappe.whitelist()
def get_permitted_multi_actions(doctype, docname):
    # fetch only the funnel actions this doctype , docname and user or role
    funnel_actions_list = frappe.get_all(
        "CN Doc Funnel Actions",
        filters={'status': 'pending', 'doc_type': doctype, 'doc_name': docname},
        fields=["*"],
        order_by="creation"
    )

    if not len(funnel_actions_list):
        return

    for action in funnel_actions_list:
        if is_executable_by_current_user(action.user_role):
            return action


@frappe.whitelist()
def get_all_permitted_multi_actions():
    # fetch only the funnel actions this doctype , docname and user or role
    funnel_actions_list = frappe.get_all(
        "CN Doc Funnel Actions",
        filters={'status': 'pending'},
        fields=["*"],
        order_by="creation"
    )

    permitted_multi_actions = []
    for funnel_actions in funnel_actions_list:
        if is_executable_by_current_user(funnel_actions.user_role):
            permitted_multi_actions.append(funnel_actions)

    return permitted_multi_actions


@frappe.whitelist()
def get_doctype_list():
    funnel_actions_list = frappe.get_all("CN Doc Funnel Actions", fields=['doc_type'])
    actions_visible_doctypes = [a.doc_type for a in funnel_actions_list]
    return list(set(actions_visible_doctypes))


def complete_doc_action(doc_action_name, selected_option, user_id, variables, session_id):
    doc = frappe.get_doc("CN Doc Funnel Actions", doc_action_name)
    funnel_task = frappe.get_doc("Funnel Task", doc.task)

    funnel_workflow = frappe.get_doc("Funnel Workflow", funnel_task.workflow)
    workflow_variables = json.loads(funnel_workflow.variables)

    update_task_status(
        funnel_task.name,
        task_states.COMPLETED,
        f"{doc.doc_type}({doc.doc_name}) {doc.status} by {user_id}",
    )
    actions = get_next_action_nodes_with_source_handle_id(funnel_task.target_node_id, selected_option)
    funnel_workflow.variables = json.dumps(
        {
            "trigger_user_id": user_id,  # it can be replaced by the actual used who triggered the funnel
            "event": "chatnext_trigger",
            **workflow_variables,
            **variables,
            "session_id": session_id,
            "user_id": user_id,  # last user who performed any action
        }
    )
    funnel_workflow.save(ignore_permissions=True)
    for action_node in actions:
        create_new_task(
            funnel_task.workflow, action_node.id, funnel_task.target_node_id, funnel_task.name
        )
    queue_execute_pending_tasks()

    doc.status = "completed"
    doc.completed_by = user_id
    doc.save(ignore_permissions=True)


def on_doc_action_form_submitted(submission, doc_action_name, selected_option, session_id, user_id,
                                 submission_variable):
    complete_doc_action(doc_action_name, selected_option, user_id, {
        submission_variable: submission
    }, session_id)


@frappe.whitelist()
def select_event_from_options(selected_option, data, variables=None, doctype=None):
    if variables is None:
        variables = {}

    user_id = frappe.session.user
    set_funnel_user()

    data = json.loads(data)
    doc_action_name = data["name"]
    doc = frappe.get_doc("CN Doc Funnel Actions", doc_action_name)
    funnel_task = frappe.get_doc("Funnel Task", doc.task)

    funnel_workflow = frappe.get_doc("Funnel Workflow", funnel_task.workflow)
    workflow_variables = json.loads(funnel_workflow.variables)
    session_id = workflow_variables.get("session_id")

    if doc.open_chatnext_assistant:
        session_id = session_id or str(uuid.uuid4())
        target_node_id = funnel_task.target_node_id
        target_node = get_node_from_id(target_node_id)[0]
        target_node_data = json.loads(target_node.data)
        buttons = target_node_data['buttons']
        selected_button = None
        for button in buttons:
            if button['option'] == selected_option:
                selected_button = button
                break

        if not selected_button:
            raise Exception('select a valid option')

        form_question = selected_button.get('formQuestion', {})
        is_info_required = form_question.get('info_required')
        if is_info_required:
            container_data = form_question.get('container', {})
            submission_variable = container_data.get('answer_var')
            create_form_conversation(container_data, workflow_variables, user_id, session_id, {
                "method": 'nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_assistant_multi_actions.on_doc_action_form_submitted',
                "payload": {
                    'doc_action_name': doc_action_name,
                    'selected_option': selected_option,
                    'submission_variable': submission_variable
                }
            })
        else:
            # show loading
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
            complete_doc_action(doc_action_name, selected_option, user_id, variables, session_id)

        if doc.open_chatnext_assistant:
            return {"session": session_id}

    complete_doc_action(doc_action_name, selected_option, user_id, variables, session_id)
    return {
        "docname": get_translated_doc_name(doctype) if doctype else None,
    }
