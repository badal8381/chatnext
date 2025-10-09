import json
import uuid

import frappe
from nextai.funnel.doctype.funnel_task.actions.chatnext_assistant_trigger import (
    chatnext_assistant_trigger,
)
from nextai.funnel.doctype.funnel_task.api import get_chatnext_assistant_trigger_list
from nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_assistant_form_question import (
    chatnext_assistant_form_question,
)
from nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_assistant_text_question import (
    handle_chatnext_assistant_text_response,
)
from nextai.funnel.doctype.funnel_task.funnel_task import (
    set_funnel_user,
    queue_execute_pending_tasks,
)
from nextai.funnel.doctype.funnel_task.utils.can_execute_funnel import can_execute
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task
from nextai.funnel.doctype.funnel_task.utils.extract_data_from_text import (
    extract_data_from_text,
)
from nextai.funnel.doctype.funnel_task.utils.find_best_text_match import (
    find_best_text_match,
)
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import (
    get_action_nodes_from_trigger,
)

cna_conversation_doctype = "CNA Conversation"


# nextai.funnel.doctype.funnel_task.triggers.chatnext_assistant_trigger.trigger
@frappe.whitelist()
def trigger(
    definition_name,
    variables=None,
    skip_first_message=False,
    session_id=None,
    need_docname=False,
):
    if variables is None:
        variables = {}

    if type(variables) is str:
        variables = json.loads(variables)

    session_id = session_id or str(uuid.uuid4())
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

    if page_type == "doctype" and not variables.get("docname") and not need_docname:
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

    variables = {
        "event": "chatnext_trigger",
        "session_id": session_id,
        "user_id": user_id,
        "trigger_user_id": user_id,
        **variables,
    }
    # create workflow
    workflow = frappe.get_doc(
        {
            "doctype": "Funnel Workflow",
            "funnel": trigger_doc.parent,
            "variables": json.dumps(variables, default=str),
        }
    )
    workflow.insert(ignore_permissions=True)
    workflow.reload()

    # create conversation
    if not skip_first_message:
        conversation = frappe.get_doc(
            {
                "doctype": cna_conversation_doctype,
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

    variables = {
        "workflow": workflow.name,
        **variables,
    }

    if need_docname:
        chatnext_assistant_trigger(trigger_doc, variables)
    else:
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


def iso_to_frappe_datetime(date_str: str) -> str | None:
    if not date_str:
        return None
    return frappe.utils.format_datetime(date_str, "yyyy-MM-dd HH:mm:ss")


def update_with_data_from_form_submission(form_json, submission, workflow_id):
    if not workflow_id or not form_json: return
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
            user_field["selectedSyncField"], user_field['selectedSyncDoctype'], \
                user_field["targetDoctypeName"], user_field['key']

        target_doctype_name = format_with_variables(target_doctype_name, workflow_variables)
        applicable_from_time = submission.get('onSubmitFieldApplicableFromTime')
        applicable_to_time = submission.get('onSubmitFieldApplicableToTime')
        if applicable_from_time:
            field_value_applicablity = frappe.get_doc(
                {
                    "doctype": "Field Value Update Applicablity",
                    "status": "Pending",
                    "from_date_time": iso_to_frappe_datetime(applicable_from_time),
                    "to_date_time": iso_to_frappe_datetime(applicable_to_time),
                    "applicable_value": json.dumps([submission[value_field]]),
                    "target_doctype": selected_sync_doctype,
                    "target_docname": target_doctype_name,
                    "target_field": selected_sync_field,
                }
            )
            field_value_applicablity.insert(ignore_permissions=True, ignore_links=True)
        else:
            target_doc = frappe.get_doc(selected_sync_doctype, target_doctype_name)
            target_doc.update(
                {
                    selected_sync_field: submission[value_field]
                }
            )
            target_doc.save(ignore_permissions=True)


# on_form_submit, on_submit
# nextai.funnel.doctype.funnel_task.triggers.chatnext_assistant_trigger.submit_form
@frappe.whitelist(allow_guest=True)
def submit_form(message_id, data):
    user_id = frappe.session.user
    set_funnel_user()

    form_conversation = frappe.get_doc(
        cna_conversation_doctype,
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
            "doctype": cna_conversation_doctype,
            "status": "submitted",
            "user": user_id,
            "session": session_id,
            "id": str(uuid.uuid4()),
            "author": "User",
            "message_type": "Submission",
            "workflow": form_conversation.workflow,
            "message": json.dumps(
                {"submission": data, "form_message_id": message_id},
                default=str,
                indent=2,
            ),
        }
    )
    conversation.insert(ignore_permissions=True)

    form_conversation.status = "submitted"
    prev_message = json.loads(form_conversation.message)

    on_submit_data = prev_message.get('on_submit')
    submission_payload = on_submit_data.get('payload', {}) if on_submit_data else {}

    if submission_payload.get('show_in_chat_history'):
        form_conversation.show_in_chat_history = True

    form_conversation.message = json.dumps(
        {
            **prev_message,
            "submission_data": data,
            "submission_message_id": conversation.id,
        },
        default=str,
        indent=2,
    )
    form_conversation.save(ignore_permissions=True)

    frappe.db.commit()

    # update with data from form submission
    form_json = prev_message['form']
    if prev_message.get("enable_data_update_on_submit"):
        update_with_data_from_form_submission(form_json, data, form_conversation.workflow)

    if on_submit_data:
        submission_method = on_submit_data['method']
        frappe.call(
            submission_method, **{
                **submission_payload,
                'submission': data,
                'session_id': session_id,
                'user_id': user_id,
                'form_message': prev_message,
                'workflow_id': form_conversation.workflow
            }
        )
    else:
        chatnext_assistant_form_question(session_id, data, form_conversation.workflow)
    return True


# nextai.funnel.doctype.funnel_task.triggers.chatnext_assistant_trigger.add_user_message
@frappe.whitelist(allow_guest=True)
def add_user_message(session_id: str, message: str):
    user_id = frappe.session.user
    set_funnel_user()

    if not frappe.db.exists(
            cna_conversation_doctype, {"session": session_id, "user": user_id}
    ):
        raise frappe.ValidationError("Conversation not found")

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
    frappe.db.commit()

    handle_chatnext_assistant_text_response(session_id, message, user_id)
    return True


def create_conversation_async(function_args):
    route = function_args["route"]
    page_type = function_args["page_type"]
    page_name = function_args["page_name"]
    message = function_args["message"]
    variables = function_args["variables"]
    previous_session_id = function_args["previous_session_id"]
    user_id = function_args["user_id"]
    session_id = function_args["session_id"]

    frappe.session.user = user_id

    executable_triggers = get_chatnext_assistant_trigger_list(
        route, page_type, page_name
    )

    doctype_specific_triggers = frappe.db.sql(
        """
            SELECT *, (SELECT funnel FROM `tabFunnel Published` WHERE name = `tabFunnel Definition`.parent) AS funnel_name
            FROM `tabFunnel Definition`
            WHERE `element_type` = 'Trigger' 
            AND parenttype = 'Funnel Published' 
            AND parent IN (
                SELECT name 
                FROM `tabFunnel Published`
                WHERE published = 1
            )
            AND type = 'chatnext_assistant_trigger'
            AND (
                JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.page_type')) = 'doctype'
            )
        """,
        values={},
        as_dict=1,
    )

    trigger_commands = [
        {"command": json.loads(t.data).get("name_of_action"), "definition": t}
        for t in (executable_triggers + doctype_specific_triggers)
    ]
    best_suitable_command = find_best_text_match(
        [t["command"] for t in trigger_commands], message
    )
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
            extracted_data_string = extract_data_from_text(
                message, best_suitable_command, funnel.assistant_form_fields
            )
            if not variables:
                variables = {}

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
            def_data = json.loads(best_suitable_trigger_definition[0].data)
            doctype = def_data.get("doctype")
            variables = {
                "common_assistant_prefill_data": common_assistant_prefill_data,
                "doctype": doctype,
                **variables,
            }

            return trigger(
                best_suitable_trigger_definition[0].name,
                variables,
                True,
                session_id,
                best_suitable_trigger_definition[0] in doctype_specific_triggers,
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


# nextai.funnel.doctype.funnel_task.triggers.chatnext_assistant_trigger.create_new_conversation
@frappe.whitelist()
def create_new_conversation(
    message: str,
    route: str,
    page_type: str = "",
    page_name: str = "",
    variables=None,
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
        "route": route,
        "page_type": page_type,
        "page_name": page_name,
        "message": message,
        "variables": variables,
        "previous_session_id": previous_session_id,
        "user_id": user_id,
        "session_id": session_id,
    }

    frappe.enqueue(
        "nextai.funnel.doctype.funnel_task.triggers.chatnext_assistant_trigger.create_conversation_async",
        function_args=async_function_args,
    )
    # create_conversation_async(async_function_args)

    return {"session": session_id}


# nextai.funnel.doctype.funnel_task.triggers.chatnext_assistant_trigger.on_complete_ui_action
@frappe.whitelist()
def on_complete_ui_action(message_id: str):
    user_id = frappe.session.user
    set_funnel_user()
    ui_action_conversation = frappe.get_doc(
        cna_conversation_doctype,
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
