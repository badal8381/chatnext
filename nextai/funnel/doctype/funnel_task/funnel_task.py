# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt
import json
import traceback
from datetime import datetime

import frappe
from frappe.model.document import Document

from nextai.funnel.doctype.funnel_task.actions.doc_filter import doc_filter
from nextai.funnel.doctype.funnel_task.actions.send_mail import send_mail
from nextai.funnel.doctype.funnel_task.actions.send_whatsapp import send_whatsapp
from nextai.funnel.doctype.funnel_task.actions.wait_node import wait_node
from . import node_names
from . import task_states
from .utils.create_update_task import update_task_status, create_new_task
from .utils.get_action_nodes import get_action_node_from_id, get_next_action_nodes_with_source_handle_id, \
    get_next_action_nodes
from .utils.get_pending_tasks import get_all_pending_tasks


class FunnelTask(Document):
    pass


def execute_custom_action_node(action_node, data):
    node_doc = frappe.get_doc("Funnel Node", action_node.type)

    if not node_doc:
        raise Exception("No node found with id:" + action_node.type)

    if not node_doc.is_custom:
        raise Exception("Node is not custom node:" + node_doc.name)

    python_function_dotted_path = node_doc.python_function_dotted_path
    if not python_function_dotted_path:
        raise Exception("No python function defined for node:" + node_doc.name)

    try:
        return frappe.call(python_function_dotted_path, action_node=action_node, task_data=data)
    except Exception as e:
        raise Exception("Error executing custom node:" + str(e))


def execute_node(node_id, data):
    # get node data
    action_nodes = get_action_node_from_id(node_id)
    if not len(action_nodes):
        raise Exception("No action found with id:" + node_id)

    action_node = action_nodes[0]

    # fetch latest doc data
    if data.get("doc"):
        data["doc"] = frappe.get_doc(data["doc"]["doctype"], data["doc"]["name"]).as_dict()
    else:
        raise Exception("No doc found in data to execute node: (" + node_id + ") " + action_node.type)

    funnel_node = frappe.get_doc("Funnel Node", action_node.type)
    if funnel_node.is_custom:
        return execute_custom_action_node(action_node, data)
    elif action_node.type == node_names.WAIT_NODE:
        return wait_node(action_node, data)
    elif action_node.type == node_names.FILTER:
        return doc_filter(action_node, data)
    elif action_node.type == node_names.SEND_MAIL:
        return send_mail(action_node, data)
    elif action_node.type == node_names.SEND_WHATSAPP:
        return send_whatsapp(action_node, data)
    else:
        raise Exception("Action type not handled:" + action_node.type)


def execute_task(task):
    update_task_status(task, task_states.EXECUTING)

    # get action node
    task_data = json.loads(task.data)
    target_node_id = task.target_node_id

    return_data = {}
    try:
        return_data = execute_node(target_node_id, task_data)
    except Exception as e:
        exec_trace = traceback.format_exc()
        stack_trace = traceback.format_stack()
        return update_task_status(task, task_states.FAILED, {
            "error": str(e),
            "exec_trace": exec_trace,
            "stack_trace": stack_trace
        })

    result = return_data.get("result") or None
    execute_after = return_data.get("execute_after") or datetime.now()
    task_info = return_data.get("task_info") or None
    source_handle_id = return_data.get("source_handle_id") or None
    skip_task_creation = return_data.get("skip_task_creation") or False

    # TODO: validate if `result` contains all keys of `task_data`

    update_task_status(task, task_states.COMPLETED, result)

    if skip_task_creation:
        return False

    # get next following actions
    next_action_nodes = []
    if source_handle_id:
        next_action_nodes = get_next_action_nodes_with_source_handle_id(target_node_id, source_handle_id)
    else:
        next_action_nodes = get_next_action_nodes(target_node_id)

    # create new tasks
    for action_node in next_action_nodes:
        create_new_task(result, action_node.id, target_node_id, task.name, execute_after, task_info)

    has_tasks_to_execute = len(next_action_nodes) and not return_data.get("execute_after")
    return has_tasks_to_execute


def queue_execute_pending_tasks():
    frappe.enqueue('nextai.funnel.doctype.funnel_task.funnel_task.execute_all_pending_tasks',
                   is_async=True, enqueue_after_commit=True)


def execute_all_pending_tasks():
    frappe.db.commit()
    pending_tasks = get_all_pending_tasks()
    has_tasks_to_execute = False
    for task in pending_tasks:
        # change status to executing
        has_tasks_to_execute = has_tasks_to_execute or execute_task(task)
    if has_tasks_to_execute:
        queue_execute_pending_tasks()


def on_cron_trigger():
    execute_all_pending_tasks()
