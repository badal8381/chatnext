import json
import traceback

import frappe

from nextai.funnel.doctype.funnel_task import taskStates, actions
from nextai.funnel.doctype.funnel_task.funnel_task import create_new_task, update_task_status, get_next_action_nodes, \
    get_next_action_nodes_with_source_handle_id
from nextai.funnel.doctype.funnel_task.utils import get_actions_from_trigger, get_action_node_from_id
from nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message import send_message


# TODO: smart detection for node integrity
# TODO: smart detect previous nodes output
# TODO: awaiting trigger node task can create pending tasks
# TODO: pending task can create awaiting trigger task

def log(*args):
    print(*args)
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
            type = 'Whatsapp Message Trigger'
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


def execute_collect_node(collect_node, answers, contact, result):
    if not collect_node.type == "Whatsapp Message Collect":
        return

    node_data = json.loads(collect_node.data)
    # send answers back to the contact
    if node_data.get("message_answers"):
        answerStr = 'Your answers are:\n'
        # log("answers", answers)
        for answer_key in answers:
            # log("answer_key", answer_key)
            answer = answers.get(answer_key)
            # log("message_name", message_name)
            if answer:
                answerStr += answer_key + ": " + answer + "\n"
        send_message(contact, answerStr)
    # send message before terminating question answer flow
    if node_data.get("send_terminal_message") and node_data.get("terminal_message"):
        send_message(contact, str(node_data.get("terminal_message")))

    next_action_nodes = get_next_action_nodes(collect_node.id)
    # log("next_action_nodes", next_action_nodes)
    for action_node in next_action_nodes:
        node_doc = frappe.get_doc("Funnel Node", action_node.type)
        # log("node_doc", node_doc)
        # TODO: implement all type of nodes execution
        if node_doc.is_custom:
            actions.execute_custom_node(action_node, result, node_doc)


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
            # log("message", message.get("message"))
            if message.get("message"):
                # log("send_message", contact, str(message.get("message")))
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


def match_filter(filter_data, text):
    # log("match_filter", filter_data, text)
    if filter_data.get("filterType") == "regex":
        import re
        value = filter_data.get("filterValue")
        # log("pattern", pattern)
        if not value:
            return False
        return re.match(value, text)
    if filter_data.get("filterType") == "contains":
        value = filter_data.get("filterValue")
        if not value:
            return False
        return value in text
    if filter_data.get("filterType") == "equals":
        value = filter_data.get("filterValue")
        if not value:
            return False
        return value == text
    if filter_data.get("filterType") == "notEquals":
        value = filter_data.get("filterValue")
        if not value:
            return False
        return value != text
    if filter_data.get("filterType") == "set":
        if not text:
            return False
        return True
    if filter_data.get("filterType") == "notSet":
        if text:
            return False
        return True
    return False


def match_filters(filters_data, text):
    # log("match_filters", filters_data, text)
    if not filters_data:
        return False
    for filter_data in filters_data:
        if not match_filter(filter_data, text):
            return False
    return True


def match_answer_filter(filters_data, answers):
    # log("match_answer_filter", filters_data, answers)
    if not filters_data:
        return False
    for filter_data in filters_data:
        answer = answers.get(filter_data.get("questionKey"))
        if not match_filter(filter_data, str(answer)):
            return False
    return True


def execute_answer_filter(answer_filter_node, doc, answers, result, task_data, task):
    filter_data = json.loads(answer_filter_node.data)
    # log("filter_data", filter_data, filter_data.get("applyFilterOnLastAnswer"), answers)

    handle_name = "no"
    if filter_data.get("applyFilterOnLastAnswer"):
        # get last message from doc and apply filter
        last_message = doc.get("message_body")
        if match_filters(filter_data.get("filters"), last_message):
            handle_name = "yes"
    else:
        if match_answer_filter(filter_data.get("key_filters"), answers):
            handle_name = "yes"
    next_action_nodes = get_next_action_nodes_with_source_handle_id(answer_filter_node.id, handle_name)
    # log("next_action_nodes", next_action_nodes)
    for action_node in next_action_nodes:
        # log("action_node", action_node.type)
        if action_node.type == "Whatsapp Question Answer":
            execute_question_node(doc, action_node, doc.get("to") or doc.get("from"), answer_filter_node.id, result)
        if action_node.type == "Whatsapp Answer Filter":
            execute_answer_filter(action_node, doc, answers, result, task_data, task)
        if action_node.type == "Whatsapp Message Collect":
            execute_collect_node(action_node, answers, doc.get("to") or doc.get("from"), result)
        if action_node.type == "Set Whatsapp Answer":
            execute_set_answer_node(action_node, answers, task_data, result, doc, task)


def execute_set_answer_node(set_answer_node, answers, task_data, result, doc, task):
    if not set_answer_node.type == "Set Whatsapp Answer":
        return
    node_data = json.loads(set_answer_node.data)
    # log("node_data", node_data)
    question_key = node_data.get("question_key")
    # log("question_key", question_key)
    answer = node_data.get("answer")
    # log("value", value)
    if question_key and answer:
        answers = {
            **answers,
            question_key: answer
        }
        # log("answers", answers)
        result = {
            **result,
            "answers": answers,
        }
    next_action_nodes = get_next_action_nodes(set_answer_node.id)
    # log("next_action_nodes", next_action_nodes)
    for action_node in next_action_nodes:
        log("action_node....", action_node.type)
        if not action_node.type == "Whatsapp Question Answer":
            execute_question_node(doc, action_node, task_data.get("contact"), task.target_node_id, result)
        if action_node.type == "Whatsapp Answer Filter":
            execute_answer_filter(action_node, doc, answers, result, task_data, task)
        if action_node.type == "Whatsapp Message Collect":
            execute_collect_node(action_node, answers, task_data.get("contact"), result)
        if action_node.type == "Set Whatsapp Answer":
            execute_set_answer_node(action_node, answers, task_data, result, doc, task)


# CANDO: match answer regex
def resolve_question_task(task, doc):
    # log("execute_question_node", doc, task)
    try:
        action_nodes = get_action_node_from_id(task.target_node_id)
        first_action_node = action_nodes[0]
        # log("first_action_node", first_action_node.type)
        if not first_action_node.type == "Whatsapp Question Answer":
            return

        node_data = json.loads(first_action_node.data)
        # log("node_data", node_data)
        question_key = node_data.get("question_key") or doc.name
        # log("question_key", question_key)

        taskData = json.loads(task.data)
        # log("taskData", taskData)
        answers = taskData.get("answers") or {}
        answerDocs = taskData.get("answerDocs") or {}
        # log("answers", answers)
        # create new result
        answers = {
            **answers,
            question_key: doc.message_body
        }
        answerDocs = {
            **answerDocs,
            question_key: doc.name
        }
        result = {
            **taskData,
            "answers": answers,
            "answerDocs": answerDocs,
        }
        # log("result", result)
        # update task
        update_task_status(task, taskStates.COMPLETED, result)
        # get next action nodes
        next_action_nodes = get_next_action_nodes(task.target_node_id)
        # log("next_action_nodes--", next_action_nodes)
        # if no next action nodes then return
        if len(next_action_nodes) == 0:
            return
        # for each next action node
        for action_node in next_action_nodes:
            log("action_node", action_node.type)
            # check next action node is question node
            if not action_node.type == "Whatsapp Question Answer":
                execute_question_node(doc, action_node, taskData.get("contact"), task.target_node_id, result)
            if action_node.type == "Whatsapp Answer Filter":
                execute_answer_filter(action_node, doc, answers, result, taskData, task)
            if action_node.type == "Whatsapp Message Collect":
                execute_collect_node(action_node, answers, taskData.get("contact"), result)
            if action_node.type == "Set Whatsapp Answer":
                execute_set_answer_node(action_node, answers, taskData, result, doc, task)
    except Exception as e:
        log("error", str(e))
        # log("error: ", str(e))
        trace = traceback.format_exc()
        update_task_status(task, taskStates.FAILED, {
            "error": str(e),
            "trace": trace
        })


# nextai.funnel.doctype.funnel_task.triggers.on_new_whatsapp_message.on_new_whatsapp_message
def on_new_whatsapp_message(doc, trigger_method):
    # log("wa", doc.as_dict())
    if not doc.type == "Incoming":
        return
    # log("Incoming", doc.as_dict())
    try:
        # get contact from whatsapp message
        whatsappContact = doc.get("to") or doc.get("from")
        # log("whatsappContact", whatsappContact)
        # get pending tasks for this contact
        awaiting_question_tasks = get_awaiting_whatsapp_question_tasks(whatsappContact)
        # log("awaiting_question_tasks", awaiting_question_tasks)
        # if it has no pending tasks and matches trigger then create new task
        if len(awaiting_question_tasks) == 0:
            # get all triggers for new message
            triggers = get_all_new_message_triggers()
            # log("triggers", triggers)
            # for each trigger
            for trigger in triggers:
                # check for trigger word
                triggerData = json.loads(trigger.data)
                triggerOnFirstMessage = triggerData.get("triggerOnFirstMessage")
                triggerWord = None if triggerOnFirstMessage else triggerData.get("triggerWord")
                # need to check if create task can be created
                canCreateTask = False
                # if it has no trigger word
                # log("triggerWord", triggerWord, "triggerOnFirstMessage", triggerOnFirstMessage)
                if not triggerWord:
                    # get previous messages from this contact
                    totalMessageCount = get_previous_message_count(whatsappContact)
                    # log("totalMessageCount", totalMessageCount)
                    # if it has no previous message from this contact
                    if totalMessageCount == 1:
                        # log("Triggered by first message")
                        canCreateTask = True
                else:
                    # if it has trigger word
                    whatsappMessage = doc.message_body
                    # if message is trigger word
                    if whatsappMessage == triggerWord:
                        # log("Triggered by trigger word match")
                        canCreateTask = True

                # if can create task
                if canCreateTask:
                    # log("canCreateTask", canCreateTask)
                    # insert new task
                    question_nodes = get_actions_from_trigger(trigger.id)
                    for question_node in question_nodes:
                        # log("to execute_question_node", doc, question_node, whatsappContact, trigger.id)
                        execute_question_node(doc, question_node, whatsappContact, trigger.id)
                # log("len(get_awaiting_whatsapp_question_tasks")
                if not len(get_awaiting_whatsapp_question_tasks(whatsappContact)) == 0:
                    break
        else:
            # if has awaiting tasks save incoming message to task and trigger next task
            for task in awaiting_question_tasks:
                log("resolving task", task.name)
                resolve_question_task(task, doc)
    except Exception as e:
        log("error", str(e))
    return


def add_to_queue(doc, event):
    # on_new_whatsapp_message(doc, event)
    frappe.enqueue('nextai.funnel.doctype.funnel_task.triggers.on_new_whatsapp_message.on_new_whatsapp_message',
                   is_async=True, doc=doc, trigger_method=event, enqueue_after_commit=True, at_front=True)
