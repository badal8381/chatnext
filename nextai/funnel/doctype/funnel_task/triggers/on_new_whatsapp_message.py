import json
import traceback

import frappe

from nextai.funnel.doctype.funnel_task import taskStates
from nextai.funnel.doctype.funnel_task.funnel_task import create_new_task, update_task_status, get_next_action_nodes
from nextai.funnel.doctype.funnel_task.utils import get_actions_from_trigger
from nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message import send_message


def log(*args):
    # print(*args)
    return


def get_awaiting_whatsapp_question_tasks(contact):
    values = {
        'contact': contact,
        "execution_status": taskStates.AWAITING_TRIGGER
    }
    nodes = frappe.db.sql("""
     SELECT
            *
        FROM
            `tabFunnel Task`
        WHERE
            execution_status = %(execution_status)s
            and  JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.contact')) = %(contact)s
    """, values=values, as_dict=1)
    return nodes


def get_all_new_message_triggers():
    values = {}
    nodes = frappe.db.sql("""
     SELECT
            *
        FROM
            `tabFunnel Definition`
        WHERE
            type = 'New Whatsapp Message Trigger'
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


def execute_collect_node(collect_node, answers, contact):
    if not collect_node.type == "Whatsapp Message Collect":
        return

    node_data = json.loads(collect_node.data)
    # send answers back to the contact
    if node_data.get("message_answers"):
        answerStr = 'Your answers are:\n'
        count = 0
        for answer in answers:
            answerMessage = frappe.get_doc("WhatsApp Message", answer)
            if answerMessage:
                count += 1
                answerStr += str(count) + ": " + answerMessage.message_body + "\n"
        send_message(contact, answerStr)
    # send message before terminating the flow
    if node_data.get("send_terminal_message") and node_data.get("terminal_message"):
        send_message(contact, str(node_data.get("terminal_message")))


def execute_question_node(doc, question_node, contact, trigger_id, task_data=None):
    # check if node is question node
    if task_data is None:
        task_data = {}
    if not question_node.type == "Whatsapp Question Answer":
        return
    # send question to whatsapp
    node_data = json.loads(question_node.data)
    messages = node_data.get("messages")
    if len(messages):
        for message in messages:
            log("message", message.get("message"))
            if message.get("message"):
                log("send_message", contact, str(message.get("message")))
                send_message(contact, str(message.get("message")))
        # create awaiting task
        data = {
            **task_data,
            "contact": contact,
            "doc": {
                "doctype": doc.doctype,
                "name": doc.name,
            }
        }
        new_task = create_new_task(data, question_node.id, trigger_id)
        new_task["execution_status"] = taskStates.AWAITING_TRIGGER
        frappe.get_doc(new_task).insert(ignore_permissions=True)


# CANDO: match answer regex
def resolve_question_task(task, doc):
    log("execute_question_node", doc, task)
    try:
        taskData = json.loads(task.data)
        answers = taskData.get("answers") or []
        log("answers", answers)
        # add new message to previous messages
        answers.append(doc.name)
        # create new result
        result = {
            **taskData,
            "message": doc.as_dict(),
            "answers": answers
        }
        log("result", result)
        # update task
        update_task_status(task, taskStates.COMPLETED, result)
        # get next action nodes
        next_action_nodes = get_next_action_nodes(task.target_node_id)
        # if no next action nodes then return
        if len(next_action_nodes) == 0:
            return
        # for each next action node
        for action_node in next_action_nodes:
            log("action_node", action_node.type)
            # check next action node is question node
            if not action_node.type == "Whatsapp Question Answer":
                if action_node.type == "Whatsapp Message Collect":
                    execute_collect_node(action_node, answers, taskData.get("contact"))
                continue
            execute_question_node(doc, action_node, taskData.get("contact"), task.target_node_id, result)
    except Exception as e:
        frappe.throw(e)
        log("error: ", str(e))
        trace = traceback.format_exc()
        update_task_status(task, taskStates.FAILED, {
            "error": str(e),
            "trace": trace
        })


# nextai.funnel.doctype.funnel_task.triggers.on_new_whatsapp_message.on_new_whatsapp_message
def on_new_whatsapp_message(doc, trigger_method):
    log("wa", doc.as_dict())
    if not doc.type == "Incoming":
        return
    log("Incoming", doc.as_dict())
    try:
        # get contact from whatsapp message
        whatsappContact = doc.get("to") or doc.get("from")
        log("whatsappContact", whatsappContact)
        # get pending tasks for this contact
        awaiting_question_tasks = get_awaiting_whatsapp_question_tasks(whatsappContact)
        log("awaiting_question_tasks", awaiting_question_tasks)
        # if it has no pending tasks and matches trigger then create new task
        if len(awaiting_question_tasks) == 0:
            # get all triggers for new message
            triggers = get_all_new_message_triggers()
            log("triggers", triggers)
            # for each trigger
            for trigger in triggers:
                # check for trigger word
                triggerData = json.loads(trigger.data)
                triggerOnFirstMessage = triggerData.get("triggerOnFirstMessage")
                triggerWord = None if triggerOnFirstMessage else triggerData.get("triggerWord")
                # need to check if create task can be created
                canCreateTask = False
                # if it has no trigger word
                # print("triggerWord", triggerWord, "triggerOnFirstMessage", triggerOnFirstMessage)
                if not triggerWord:
                    # get previous messages from this contact
                    previousMessageCount = get_previous_message_count(whatsappContact)
                    # print("previousMessageCount", previousMessageCount)
                    # if it has no previous message from this contact
                    if previousMessageCount == 0:
                        log("Triggered by first message")
                        canCreateTask = True
                else:
                    # if it has trigger word
                    whatsappMessage = doc.message_body
                    # if message is trigger word
                    if whatsappMessage == triggerWord:
                        log("Triggered by trigger word match")
                        canCreateTask = True

                # if can create task
                if canCreateTask:
                    # insert new task
                    question_nodes = get_actions_from_trigger(trigger.id)
                    for question_node in question_nodes:
                        log("to execute_question_node", doc, question_node, whatsappContact, trigger.id)
                        execute_question_node(doc, question_node, whatsappContact, trigger.id)
                log("len(get_awaiting_whatsapp_question_tasks")
                if not len(get_awaiting_whatsapp_question_tasks(whatsappContact)) == 0:
                    break
        else:
            # if has awaiting tasks save incoming message to task and trigger next task
            for task in awaiting_question_tasks:
                resolve_question_task(task, doc)
    except Exception as e:
        log("error", str(e))
    return


def add_to_queue(doc, event):
    frappe.enqueue('nextai.funnel.doctype.funnel_task.triggers.on_new_whatsapp_message.on_new_whatsapp_message',
                   is_async=True, doc=doc, trigger_method=event, enqueue_after_commit=True, at_front=True)
