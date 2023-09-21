# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt
import json
import traceback
from datetime import datetime

import frappe
from frappe.model.document import Document

from . import actions


# from .actions import send_mail, set_value, wait, conditional, increment


# import actions


class FunnelTask(Document):
    pass


# query functions
def get_actions_from_trigger(trigger_id):
    values = {
        'trigger_id': trigger_id,
    }
    # todo: update for multiple triggers targeting one action
    nodes = frappe.db.sql("""
    select * from `tabFunnel Definition` where element_type = 'Action' and id in (
        select target
        from `tabFunnel Definition`
        WHERE `element_type` = 'edge'
        and source = %(trigger_id)s
    );
    """, values=values, as_dict=1)
    return nodes


def get_triggers_from_doc_event(doctype, action):
    values = {
        'doctype': doctype,
        'action': action
    }
    # todo: update for multiple triggers targeting one action
    nodes = frappe.db.sql("""
    SELECT *
        FROM `tabFunnel Definition`
        WHERE `element_type` = 'Trigger'
        and  JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.doctype')) = %(doctype)s
        and  JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.action')) = %(action)s
    """, values=values, as_dict=1)
    return nodes


def get_action_node_from_id(node_id):
    values = {
        'id': node_id
    }
    node = frappe.db.sql("""
        SELECT
            *
        FROM
            `tabFunnel Definition`
        WHERE element_type = 'Action'
        and id = %(id)s
    """, values=values, as_dict=1)
    return node


def get_all_pending_tasks():
    values = {
        'execution_status': 'pending'
    }
    tasks = frappe.db.sql("""
        SELECT
            *
        FROM
            `tabFunnel Task`
        WHERE
            execution_status = %(execution_status)s and
            trigger_after <= now()
    """, values=values, as_dict=1)
    return tasks


def get_next_action_nodes(action_node_id):
    values = {
        'id': action_node_id,
    }
    # todo: update for multiple triggers targeting one action
    nodes = frappe.db.sql("""
        select * from `tabFunnel Definition` where element_type = 'Action' and id in (
            select target
            from `tabFunnel Definition`
            WHERE `element_type` = 'edge'
            and source in (
                SELECT id
                FROM `tabFunnel Definition`
                WHERE `element_type` = 'Action'
                and  id = %(id)s
            )
        );
        """, values=values, as_dict=1)
    return nodes


def get_next_action_nodes_with_source_handle_id(action_node_id, handle_id):
    values = {
        'id': action_node_id,
        'handle_id': handle_id
    }
    # todo: update for multiple triggers targeting one action
    nodes = frappe.db.sql("""
        select * from `tabFunnel Definition` where element_type = 'Action' and id in (
            select target
            from `tabFunnel Definition`
            WHERE `element_type` = 'edge' and sourcehandle = %(handle_id)s
            and source in (
                SELECT id
                FROM `tabFunnel Definition`
                WHERE `element_type` = 'Action'
                and  id = %(id)s
            )
        );
        """, values=values, as_dict=1)
    return nodes


# trigger nodes
def on_trigger_doc_events(doc, method):
    triggers = get_triggers_from_doc_event(doc.doctype, method)
    data = {
        "doc": doc.as_dict(),
        "event": method
    }
    for trigger in triggers:
        actions = get_actions_from_trigger(trigger.id)
        for action_node in actions:
            new_task = create_new_task(data, action_node.id, trigger.id, info={
                "trigger": method,
                "doctype": doc.doctype,
                "name": doc.name
            })
            frappe.get_doc(new_task).insert(ignore_permissions=True)
    return


# processing functions
def create_new_task(data, target_id, trigger_node_id, after=datetime.now(), parent_task_name="", info=None):
    return {
        "doctype": "Funnel Task",
        "data": data,
        "trigger_after": str(after),
        "target_node_id": target_id,
        "trigger_node_id": trigger_node_id,
        "execution_status": "pending",
        "parent_task": parent_task_name,
        "info": json.dumps(info, default=str, indent=6) if info else None
    }


def update_task_status(task, status, result=None):
    task = frappe.get_doc("Funnel Task", task["name"])
    task.execution_status = status
    if result:
        task.result = json.dumps(result, default=str, indent=6)
    task.save()
    return task


def execute_task(task):
    # get action node
    action_nodes = get_action_node_from_id(task.target_node_id)
    if not len(action_nodes):
        return update_task_status(task, "failed", {
            "error": "No action found with id:" + task.target_node_id
        })

    action_node = action_nodes[0]
    task_data = json.loads(task.data)

    # execute task and get result
    return_data = None
    try:
        # fetch latest doc data
        if task_data.get("doc"):
            task_data["doc"] = frappe.get_doc(task_data["doc"]["doctype"], task_data["doc"]["name"]).as_dict()

        # execute task
        if action_node.type == "Set Value":
            return_data = actions.set_value(action_node, task_data)
        elif action_node.type == "Wait":
            return_data = actions.wait(action_node, task_data)
        elif action_node.type == "Increment":
            return_data = actions.increment(action_node, task_data)
        elif action_node.type == "Conditional":
            return_data = actions.conditional(action_node, task_data)
        elif action_node.type == "Filter":
            return_data = actions.doc_filter(action_node, task_data)
        elif action_node.type == "Send Mail":
            return_data = actions.send_mail(action_node, task_data)
        elif action_node.type == "Send Whatsapp":
            return_data = actions.send_template_whatsapp_message(action_node, task_data)
        else:
            return update_task_status(task, "failed", {
                "error": "Action type not handled:" + action_node.type
            })
    except Exception as e:
        trace = traceback.format_exc()
        return update_task_status(task, "failed", {
            "error": str(e),
            "trace": trace
        })

    result = None
    execute_after = datetime.now()
    info = None

    if "result" in return_data:
        result = return_data["result"]
    if "execute_after" in return_data:
        execute_after = return_data["execute_after"]
    if "info" in return_data:
        info = return_data["info"]

    update_task_status(task, "completed", result)

    # get next following actions
    next_action_nodes = []
    if "source_handle_id" in return_data:
        next_action_nodes = get_next_action_nodes_with_source_handle_id(action_node.id, return_data["source_handle_id"])
    else:
        next_action_nodes = get_next_action_nodes(action_node.id)

    # create new tasks
    for action_node in next_action_nodes:
        new_task = create_new_task(result, action_node.id, task.target_node_id, execute_after, task.name, info=info)
        frappe.get_doc(json.loads(json.dumps(new_task, default=str))).insert()


def on_cron_trigger():
    # get all pending tasks
    pending_tasks = get_all_pending_tasks()
    for task in pending_tasks:
        execute_task(task)
    return
