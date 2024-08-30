import json

import frappe

from nextai.funnel.doctype.funnel_task.funnel_task import queue_execute_pending_tasks
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import (
    get_action_nodes_from_trigger,
)
from nextai.funnel.doctype.funnel_task.utils.logger import debug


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
                "body": whatsapp_message.body or "",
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


def on_new_whatsapp_message(doc, event):
    if doc.type != "Incoming":
        return
    try:
        personal_whatsapp_trigger(doc)
    except Exception as e:
        debug(str(e))
        print(e)
