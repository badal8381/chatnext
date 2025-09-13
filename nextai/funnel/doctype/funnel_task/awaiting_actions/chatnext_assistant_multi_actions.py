import json
import uuid

import frappe
from nextai.funnel.doctype.funnel.funnel_user import get_funnel_user_id
from nextai.funnel.doctype.funnel_task import task_states
from nextai.funnel.doctype.funnel_task.actions.chatnext_assistant_form_question import create_form_conversation, get_form_json
from nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_dynamic_multi_actions import action_select_handler
from nextai.funnel.doctype.funnel_task.funnel_task import (
    queue_execute_pending_tasks,
    set_funnel_user,
    create_new_task,
)
from nextai.funnel.doctype.funnel_task.utils.create_update_task import (
    update_task_status,
)
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import (
    get_next_action_nodes_with_source_handle_id, get_node_from_id,
)
from nextai.utils import get_translated_doc_name


def is_for_current_user(todo_doc):
    user_id = frappe.session.user
    if todo_doc.allocated_to == user_id:
        return True
    user_roles = frappe.get_roles(user_id)
    if todo_doc.role in user_roles:
        return True
    return False


def get_pending_actions(doctype=None, docname=None, status=None, role=None, user=None, fields=None):
    filters = {
        'custom_approval_type': ("in", ["Multi Actions", "Approval Matrix"]),
        'status': "Open",
    }
    if doctype: filters["reference_type"] = doctype
    if docname: filters["reference_name"] = docname
    if status: filters["status"] = status
    if role: filters["role"] = role
    if user: filters["allocated_to"] = user
    return frappe.get_all("ToDo", filters=filters, fields=fields or ["*"], order_by="creation")


def restrict_modification_on_approval_pending(doc, event):
    user_id = frappe.session.user
    # allow administrator and funnel user only to update always
    if user_id == 'Administrator' or user_id == get_funnel_user_id():
        return

    todo_actions_list = get_pending_actions(doctype=doc.doctype, docname=doc.name, status="Open")
    if not len(todo_actions_list):
        return
    for todo_action in todo_actions_list:
        if is_for_current_user(todo_action):
            return

    frappe.throw("You cannot update this document")


@frappe.whitelist()
def get_permitted_multi_actions(doctype, docname):
    # fetch only the funnel actions this doctype , docname and user or role
    funnel_actions_list = get_pending_actions(doctype=doctype, docname=docname, fields=['*'])
    if not len(funnel_actions_list):
        return

    for action in funnel_actions_list:
        if is_for_current_user(action):
            return {
                **action,
                'options_data': action.custom_doctype_actions
            }


@frappe.whitelist()
def get_all_permitted_multi_actions():
    return get_pending_actions()


@frappe.whitelist()
def get_doctype_list():
    funnel_actions_list = get_pending_actions(fields=['reference_type'])
    actions_visible_doctypes = [a.reference_type for a in funnel_actions_list]
    return list(set(actions_visible_doctypes))


def complete_doc_action(doc_action_name, selected_option, user_id, variables, session_id):
    doc = frappe.get_doc("ToDo", doc_action_name)
    funnel_task = frappe.get_doc("Funnel Task", doc.custom_funnel_task)

    funnel_workflow = frappe.get_doc("Funnel Workflow", funnel_task.workflow)
    workflow_variables = json.loads(funnel_workflow.variables)

    update_task_status(
        funnel_task.name,
        task_states.COMPLETED,
        f"{doc.reference_type}({doc.reference_name}) {doc.status} by {user_id}",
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

    doc.status = "Closed"
    doc.custom_selected_doctype_action = selected_option
    doc.save(ignore_permissions=True)


def create_form_prefill_data(form_json, workflow_variables):
    form_components = form_json.get('components', [])
    # TODO: handle/find nested components & containers
    fetchable_user_fields = [
        f for f in form_components if
        f.get('isCustomUserField') and f.get("fetchDataOnFormLoad")
    ]
    if not fetchable_user_fields: return None
    submission_data = {}
    for user_field in fetchable_user_fields:
        selected_sync_field, selected_sync_doctype, target_doctype_name, value_field = \
            user_field["selectedSyncField"], user_field['selectedSyncDoctype'], user_field["targetDoctypeName"], user_field['key']
        target_doctype_name = format_with_variables(target_doctype_name, workflow_variables)
        target_doc = frappe.get_doc(selected_sync_doctype, target_doctype_name)
        field_value = target_doc.get(selected_sync_field)
        submission_data[value_field] = field_value
    return submission_data


def update_with_data_from_form_submission(form_json, submission, workflow_id):
    form_components = form_json.get('components', [])
    # TODO: handle/find nested components & containers
    updatable_user_fields = [
        f for f in form_components if
        f.get('isCustomUserField') and f.get("updateFieldOnFormSubmit")
    ]
    if not updatable_user_fields: return
    workflow_doc = frappe.get_doc("Funnel Workflow", workflow_id)
    workflow_variables = json.loads(workflow_doc.variables)
    for user_field in updatable_user_fields:
        selected_sync_field, selected_sync_doctype, target_doctype_name, value_field = \
            user_field["selectedSyncField"], user_field['selectedSyncDoctype'], user_field["targetDoctypeName"], user_field['key']
        target_doctype_name = format_with_variables(target_doctype_name, workflow_variables)
        target_doc = frappe.get_doc(selected_sync_doctype, target_doctype_name)
        target_doc.update(
            {
                selected_sync_field: submission[value_field]
            }
        )
        target_doc.save()


def on_doc_action_form_submitted(
    submission, doc_action_name, selected_option, session_id, user_id,
    submission_variable, enable_data_update_on_submit=False, workflow_id=None, form_message=None,
):
    if enable_data_update_on_submit:
        form_json = form_message.get('form', {})
        update_with_data_from_form_submission(form_json, submission, workflow_id)
    complete_doc_action(
        doc_action_name,
        selected_option,
        user_id,
        {submission_variable: submission},
        session_id
    )


@frappe.whitelist()
def select_event_from_options(selected_option, data, variables=None, doctype=None):
    user_id = frappe.session.user
    set_funnel_user()

    data = json.loads(data)
    doc_action_name = data["name"]
    todo_doc = frappe.get_doc("ToDo", doc_action_name)

    if todo_doc.custom_approval_type == "Approval Matrix":
        return action_select_handler(todo_doc, selected_option, user_id)

    if variables is None:
        variables = {}
    funnel_task = frappe.get_doc("Funnel Task", todo_doc.custom_funnel_task)

    funnel_workflow = frappe.get_doc("Funnel Workflow", funnel_task.workflow)
    workflow_variables = json.loads(funnel_workflow.variables)
    session_id = workflow_variables.get("session_id")

    if todo_doc.custom_open_chatnext_assistant_on_action:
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
            enable_data_update_on_submit = container_data.get('enableDataUpdateOnSave')

            # fetch form json
            formio_data = get_form_json(container_data, workflow_variables)
            prefill_data = create_form_prefill_data(formio_data, workflow_variables)
            create_form_conversation(
                container_data, workflow_variables, user_id, session_id, {
                    "method": 'nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_assistant_multi_actions.on_doc_action_form_submitted',
                    "payload": {
                        'doc_action_name': doc_action_name,
                        'selected_option': selected_option,
                        'submission_variable': submission_variable,
                        'enable_data_update_on_submit': enable_data_update_on_submit,
                    }
                }, workflow_id=funnel_task.workflow, prefill_data=prefill_data, formio_data=formio_data
            )
        else:
            # show loading
            conversation = frappe.get_doc(
                {
                    "doctype": "CNA Conversation",
                    "status": "default",
                    "user": user_id,
                    "session": session_id,
                    "id": str(uuid.uuid4()),
                    "workflow": funnel_task.workflow,
                    "author": "Bot",
                    "message_type": "Loader",
                    "message": "Fetching data...",
                }
            )
            conversation.insert(ignore_permissions=True)
            complete_doc_action(doc_action_name, selected_option, user_id, variables, session_id)
        return {"session": session_id}

    complete_doc_action(doc_action_name, selected_option, user_id, variables, session_id)
    return {
        "docname": get_translated_doc_name(doctype) if doctype else None,
    }
