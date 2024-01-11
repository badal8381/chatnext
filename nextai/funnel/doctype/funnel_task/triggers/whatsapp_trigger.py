import json
import traceback

import frappe

from nextai.funnel.doctype.funnel_task import node_names, task_states
from nextai.funnel.doctype.funnel_task.awaiting_actions.on_whatsapp_reply import on_whatsapp_reply
from nextai.funnel.doctype.funnel_task.awaiting_actions.whatsapp_question_ai_qa_agent import \
    whatsapp_question_ai_qa_agent
from nextai.funnel.doctype.funnel_task.awaiting_actions.whatsapp_question_audio import whatsapp_question_audio
from nextai.funnel.doctype.funnel_task.awaiting_actions.whatsapp_question_boolean import whatsapp_question_boolean
from nextai.funnel.doctype.funnel_task.awaiting_actions.whatsapp_question_email import whatsapp_question_email
from nextai.funnel.doctype.funnel_task.awaiting_actions.whatsapp_question_file import whatsapp_question_file
from nextai.funnel.doctype.funnel_task.awaiting_actions.whatsapp_question_image import whatsapp_question_image
from nextai.funnel.doctype.funnel_task.awaiting_actions.whatsapp_question_mobile import whatsapp_question_mobile
from nextai.funnel.doctype.funnel_task.awaiting_actions.whatsapp_question_raw import whatsapp_question_raw
from nextai.funnel.doctype.funnel_task.awaiting_actions.whatsapp_question_single_choice import \
    whatsapp_question_single_choice
from nextai.funnel.doctype.funnel_task.awaiting_actions.whatsapp_question_video import whatsapp_question_video
from nextai.funnel.doctype.funnel_task.funnel_task import queue_execute_pending_tasks, set_funnel_user
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task, update_task_status
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import get_action_node_from_id, \
    get_action_nodes_from_trigger
from nextai.funnel.doctype.funnel_task.utils.logger import debug
from nextai.funnel.doctype.funnel_task.utils.update_workflow import update_workflow


def get_awaiting_whatsapp_tasks(whatsapp_number, order_by="creation", desc=1):
    values = {
        'whatsapp_number': whatsapp_number,
        "execution_status": task_states.AWAITING_TRIGGER,
        'order_by': order_by,
        'desc': "desc" if desc else "",
    }
    nodes = frappe.db.sql("""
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
                    JSON_UNQUOTE(JSON_EXTRACT(`variables`, '$.whatsapp_number')) = %(whatsapp_number)s
            )
        ORDER BY
            %(order_by)s %(desc)s
        limit 1
    """, values=values, as_dict=1)
    return nodes


def get_all_whatsapp_triggers():
    values = {}
    nodes = frappe.db.sql("""
        SELECT *
        FROM `tabFunnel Definition`
        WHERE type = 'whatsapp_trigger'  
        and parenttype = 'Funnel Published' 
        and parent in (
            SELECT name
            FROM `tabFunnel Published`
            WHERE published = 1
        )
    """, values=values, as_dict=1)
    return nodes


def get_previous_message_count(contact):
    values = {
        'contact': contact,
    }
    nodes = frappe.db.sql("""
     SELECT
            count(*)
        FROM
            `tabWhatsApp Message`
        WHERE `from` = %(contact)s or `to` = %(contact)s
    """, values=values, as_dict=1)
    if len(nodes) == 0:
        return 0
    return nodes[0].get("count(*)") or 0


def whatsapp_trigger(whatsapp_message, contact_name, whatsapp_number):
    triggers = get_all_whatsapp_triggers()
    for trigger in triggers:
        trigger_data = json.loads(trigger.data)
        if trigger_data.get("container"):
            trigger_data = {
                **trigger_data,
                **trigger_data.get("container")
            }
        trigger_on_any_message = trigger_data.get("trigger_on_any_message")
        trigger_on_first_message_only = trigger_data.get("trigger_on_first_message_only")

        can_create_task = False
        if trigger_on_any_message:
            if trigger_on_first_message_only:
                total_message_count = get_previous_message_count(contact_name)
                if total_message_count == 1:
                    can_create_task = True
            else:
                can_create_task = True
        else:
            trigger_on_text_match = trigger_data.get("trigger_on_text_match")
            trigger_text = trigger_data.get("trigger_text") or None

            message_body = whatsapp_message.message_body or ""
            can_match_trigger_text = trigger_on_text_match and message_body and trigger_text
            if can_match_trigger_text and str(message_body).lower() == str(trigger_text).lower():
                can_create_task = True

        if can_create_task:
            data = {
                "doc": whatsapp_message.as_dict(),
                "event": "after_insert",
                "contact_name": contact_name,
                "whatsapp_number": whatsapp_number,
                "last_whatsapp_message": whatsapp_message.message_body or ""
            }
            workflow = frappe.get_doc({
                "doctype": "Funnel Workflow",
                "funnel": trigger.parent,
                "variables": json.dumps(data, indent=2, default=str)
            })
            workflow.insert(ignore_permissions=True)
            actions = get_action_nodes_from_trigger(trigger.id)
            for action_node in actions:
                create_new_task(workflow.name, action_node.id, trigger.id, "")
            if len(actions):
                # set whatsapp status to marked as read
                wa_doc = frappe.get_doc("WhatsApp Message", whatsapp_message.name)
                wa_doc.mark_as_seen()
        # if len(get_awaiting_whatsapp_tasks(contact_name)) != 0:
        #     break
    if len(triggers):
        queue_execute_pending_tasks()


whatsapp_awaiting_nodes = [
    node_names.on_whatsapp_reply,
    node_names.whatsapp_question_single_choice,
    node_names.whatsapp_question_boolean,
    node_names.whatsapp_question_mobile,
    node_names.whatsapp_question_raw,
    node_names.whatsapp_question_email,
    node_names.whatsapp_question_file,
    node_names.whatsapp_question_video,
    node_names.whatsapp_question_image,
    node_names.whatsapp_question_audio,
    node_names.whatsapp_question_ai_qa_agent,
]


# move these two functions outside this when whatsapp message trigger is being implemented
def resolve_awaiting_whatsapp_tasks(whatsapp_message, contact_name):
    # get all awaiting message tasks for this contact
    # redis cache ---- check

    contact_doc = frappe.get_doc("Contact", contact_name)
    if not contact_doc:
        return

    whatsapp_number = contact_doc.get("whatsapp_id")
    if not whatsapp_number:
        return

    tasks = get_awaiting_whatsapp_tasks(whatsapp_number, desc=0)
    if len(tasks):
        # TODO: ?? execute a single task | last create task
        for task in tasks:
            try:
                # execute task
                action_node = get_action_node_from_id(task.target_node_id)[0]

                # check if chatbot enabled and need to proceed
                funnel_node = frappe.get_doc("Funnel Node", action_node.type)
                if funnel_node.get("is_chatbot_node"):
                    if contact_doc.chatbot_disabled:
                        # mark task as cancelled
                        update_task_status(task, task_states.CANCELLED, {
                            "info": "Chatbot disabled for this contact"
                        })
                        continue

                if action_node.type in whatsapp_awaiting_nodes:
                    # set whatsapp status to marked as read
                    wa_doc = frappe.get_doc("WhatsApp Message", whatsapp_message.name)
                    wa_doc.mark_as_seen()

                workflow_name = task.workflow
                workflow_doc = frappe.get_doc("Funnel Workflow", workflow_name)
                variables = frappe.parse_json(workflow_doc.variables)
                variables['contact_name'] = contact_name

                if action_node.type == node_names.on_whatsapp_reply:
                    on_whatsapp_reply(action_node, task, whatsapp_message.as_dict(), variables)
                elif action_node.type == node_names.whatsapp_question_single_choice:
                    whatsapp_question_single_choice(action_node, task, whatsapp_message.as_dict(), variables)
                elif action_node.type == node_names.whatsapp_question_boolean:
                    whatsapp_question_boolean(action_node, task, whatsapp_message.as_dict(), variables)
                elif action_node.type == node_names.whatsapp_question_mobile:
                    whatsapp_question_mobile(action_node, task, whatsapp_message.as_dict(), variables)
                elif action_node.type == node_names.whatsapp_question_raw:
                    whatsapp_question_raw(action_node, task, whatsapp_message.as_dict(), variables)
                elif action_node.type == node_names.whatsapp_question_email:
                    whatsapp_question_email(action_node, task, whatsapp_message.as_dict(), variables)
                elif action_node.type == node_names.whatsapp_question_file:
                    whatsapp_question_file(action_node, task, whatsapp_message.as_dict(), variables)
                elif action_node.type == node_names.whatsapp_question_video:
                    whatsapp_question_video(action_node, task, whatsapp_message.as_dict(), variables)
                elif action_node.type == node_names.whatsapp_question_image:
                    whatsapp_question_image(action_node, task, whatsapp_message.as_dict(), variables)
                elif action_node.type == node_names.whatsapp_question_audio:
                    whatsapp_question_audio(action_node, task, whatsapp_message.as_dict(), variables)
                elif action_node.type == node_names.whatsapp_question_ai_qa_agent:
                    whatsapp_question_ai_qa_agent(action_node, task, whatsapp_message.as_dict(), variables)

                # would not reach here if something went wrong
                update_workflow(workflow_name, variables)
            except Exception as e:
                exec_trace = traceback.format_exc()
                stack_trace = traceback.format_stack()
                update_task_status(task, task_states.FAILED, {
                    "error": str(e),
                    "exec_trace": exec_trace,
                    "stack_trace": stack_trace
                })
    else:
        # check if chatbot enabled and need to proceed
        if contact_doc.chatbot_disabled:
            return
        whatsapp_trigger(whatsapp_message, contact_name, whatsapp_number)


def on_new_whatsapp_message_created(doc, event):
    # return if outgoing message
    if doc.get("type") != "Incoming":
        return

    contact_name = doc.get("from")
    if not contact_name:
        return

    try:
        set_funnel_user()
        resolve_awaiting_whatsapp_tasks(doc, contact_name)
    except Exception as e:
        debug(str(e))
