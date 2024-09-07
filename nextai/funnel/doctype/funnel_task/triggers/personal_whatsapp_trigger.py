import json
import traceback

import frappe

from nextai.funnel.doctype.funnel_task import task_states
from nextai.funnel.doctype.funnel_task.awaiting_actions.personal_whatsapp_ai_qa_agent import (
    personal_whatsapp_ai_qa_agent,
)
from nextai.funnel.doctype.funnel_task.awaiting_actions.personal_whatsapp_text_question import (
    personal_whatsapp_text_question,
)
from nextai.funnel.doctype.funnel_task.funnel_task import queue_execute_pending_tasks
from nextai.funnel.doctype.funnel_task.utils.create_update_task import (
    create_new_task,
    update_task_status,
)
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import (
    get_action_nodes_from_trigger,
    get_action_node_from_id,
)
from nextai.funnel.doctype.funnel_task.utils.logger import debug
from nextai.funnel.doctype.funnel_task.utils.update_workflow import update_workflow


def get_all_whatsapp_triggers():
    values = {}
    nodes = frappe.db.sql(
        """
        SELECT *
        FROM `tabFunnel Definition`
        WHERE type = 'personal_whatsapp_trigger' 
        and parenttype = 'Funnel Published' 
        and parent in (
            SELECT name
            FROM `tabFunnel Published`
            WHERE published = 1
        )
    """,
        values=values,
        as_dict=1,
    )
    return nodes


def get_previous_message_count(sender_id):
    values = {
        "sender_id": sender_id,
    }
    nodes = frappe.db.sql(
        """
         SELECT
                count(*)
            FROM
                `tabCN PW Whatsapp Message`
            WHERE `user_id` = %(contact)s or `group_id` = %(contact)s
        """,
        values=values,
        as_dict=1,
    )
    if len(nodes) == 0:
        return 0
    return nodes[0].get("count(*)") or 0


def personal_whatsapp_trigger(whatsapp_message):
    triggers = get_all_whatsapp_triggers()
    for trigger in triggers:
        trigger_data = json.loads(trigger.data)
        trigger_on_any_message = trigger_data.get("trigger_on_any_message")
        trigger_on_first_message_only = trigger_data.get("trigger_on_first_message")
        trigger_on_message_type = trigger_data.get("message_type")

        if trigger_on_message_type == "personal":
            if whatsapp_message.conversation_type.lower() != "personal":
                return
        if trigger_on_message_type == "group":
            if whatsapp_message.conversation_type.lower() != "group":
                return
        can_create_task = False
        if trigger_on_any_message:
            if trigger_on_first_message_only:
                total_message_count = get_previous_message_count(
                    whatsapp_message.group_id
                    if whatsapp_message.conversation_type == "Group"
                    else whatsapp_message.user_id
                )
                if total_message_count == 1:
                    can_create_task = True
            else:
                can_create_task = True
        else:
            trigger_on_specific_message = trigger_data.get(
                "trigger_on_specific_message"
            )
            trigger_message = trigger_data.get("trigger_message") or None

            message_body = whatsapp_message.body or ""
            can_match_trigger_text = (
                trigger_on_specific_message and message_body and trigger_message
            )
            if (
                can_match_trigger_text
                and str(message_body).lower() == str(trigger_message).lower()
            ):
                can_create_task = True

        if can_create_task:
            data = {
                "doc": whatsapp_message.as_dict(),
                "event": "after_insert",
                "session_id": whatsapp_message.session,
                "whatsapp_id": whatsapp_message.user_id,
                "group_id": (
                    whatsapp_message.group_id
                    if whatsapp_message.conversation_type == "Group"
                    else None
                ),
                "message_id": whatsapp_message.message_id,
                "last_message": whatsapp_message.body or "",
                "sender_id": (
                    whatsapp_message.group_id
                    if whatsapp_message.conversation_type == "Group"
                    else whatsapp_message.user_id
                ),
            }
            workflow = frappe.get_doc(
                {
                    "doctype": "Funnel Workflow",
                    "funnel": trigger.parent,
                    "variables": json.dumps(data, indent=2, default=str),
                }
            )
            workflow.insert(ignore_permissions=True)
            actions = get_action_nodes_from_trigger(trigger.id)
            for action_node in actions:
                create_new_task(workflow.name, action_node.id, trigger.id, "")
        # if len(actions):
        #     # set whatsapp status to marked as read
        #     wa_doc = frappe.get_doc("CN PW Whatsapp Message", whatsapp_message.name)
        #     # wa_doc.mark_as_seen()
    if len(triggers):
        queue_execute_pending_tasks()


def get_awaiting_personal_whatsapp_tasks(sender_id, order_by="creation", desc=1):
    values = {
        "sender_id": sender_id,
        "execution_status": task_states.AWAITING_TRIGGER,
        "order_by": order_by,
        "desc": "desc" if desc else "",
    }
    nodes = frappe.db.sql(
        """
      SELECT
            *
        FROM
            `tabFunnel Task`
        WHERE
            execution_status =  %(execution_status)s and
            workflow in (
                SELECT
                    name
                FROM
                    `tabFunnel Workflow`
                WHERE
                    JSON_UNQUOTE(JSON_EXTRACT(`variables`, '$.sender_id')) = %(sender_id)s
            )
        ORDER BY
            %(order_by)s %(desc)s
    """,
        values=values,
        as_dict=1,
    )
    return nodes


def trigger_or_resolve_personal_whatsapp_task(whatsapp_message):
    sender_id = (
        whatsapp_message.group_id
        if whatsapp_message.conversation_type == "Group"
        else whatsapp_message.user_id
    )
    awaiting_tasks = get_awaiting_personal_whatsapp_tasks(sender_id)
    is_awaiting_task_executed = False
    for awaiting_task in awaiting_tasks:
        if is_awaiting_task_executed:
            break
        try:
            workflow_name = awaiting_task.workflow
            workflow_doc = frappe.get_doc("Funnel Workflow", workflow_name)
            variables = frappe.parse_json(workflow_doc.variables)

            action_node = get_action_node_from_id(awaiting_task.target_node_id)[0]
            if awaiting_task["target_node_name"] == "personal_whatsapp_text_question":
                personal_whatsapp_text_question(
                    action_node, variables, awaiting_task, whatsapp_message
                )
                is_awaiting_task_executed = True
            elif awaiting_task["target_node_name"] == "personal_whatsapp_ai_qa_agent":
                personal_whatsapp_ai_qa_agent(
                    action_node, variables, awaiting_task, whatsapp_message
                )
                is_awaiting_task_executed = True

            # would not reach here if something went wrong
            update_workflow(workflow_name, variables)
        except Exception as e:
            exec_trace = str(traceback.format_exc()).split("\n")
            stack_trace = traceback.format_stack()
            return update_task_status(
                awaiting_task,
                task_states.FAILED,
                {
                    "error": str(e),
                    "exec_trace": exec_trace,
                    "stack_trace": stack_trace,
                },
            )

    if not is_awaiting_task_executed:
        personal_whatsapp_trigger(whatsapp_message)


def on_new_whatsapp_message(doc, event):
    if doc.type != "Incoming":
        return
    try:
        # personal_whatsapp_trigger(doc)
        trigger_or_resolve_personal_whatsapp_task(doc)
    except Exception as e:
        debug(str(e))
        print(e)
