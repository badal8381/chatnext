# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt
import json
from datetime import datetime, timedelta

import frappe
from frappe.model.document import Document


class FunnelTask(Document):
    pass


# query functions
def get_actions_from_trigger(doctype, action):
    values = {
        'doctype': doctype,
        'action': action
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
            WHERE `element_type` = 'Trigger'
            and  JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.doctype')) = %(doctype)s
            and  JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.action')) = %(action)s
        )
    );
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
def on_insert(doc, method):
    # todo: whitelisting doc types
    actions = get_actions_from_trigger(doc.doctype, "insert")
    data = {
        "doc": doc.as_dict(),
        "event": "insert"
    }
    for action_node in actions:
        new_task = create_new_task(data, action_node.id, info={
            "trigger": "insert",
            "doctype": doc.doctype,
            "name": doc.name
        })
        frappe.get_doc(new_task).insert()
    return


# action nodes
def set_value_action(action_node, task_data):
    action_data = json.loads(action_node.data)
    src_doc = task_data['doc']
    doc = frappe.get_doc(src_doc["doctype"], src_doc["name"])

    if action_data['scope'] == "root":
        doc.set(action_data["field"], action_data["value"])

    doc.save()
    return {
        "result": {
            **task_data,
            "doc": doc.as_dict()
        }
    }


def wait_action(action_node, task_data):
    action_data = json.loads(action_node.data)
    return {
        "result": {
            **task_data
        },
        "execute_after": datetime.now() + timedelta(0, int(action_data["seconds"])),
        "info": {
            "action": "wait",
            "amount": action_data["seconds"]
        }
    }


def increment_action(action_node, task_data):
    action_data = json.loads(action_node.data)
    src_doc = task_data['doc']
    doc = frappe.get_doc(src_doc["doctype"], src_doc["name"])

    if action_data['scope'] == "root":
        doc.set(action_data["field"], int(action_data["amount"]) + int(doc.get(action_data["field"])))

    doc.save()
    return {
        "result": {
            **task_data,
            "doc": doc.as_dict()
        }
    }


def conditional_action(action_node, task_data):
    action_data = json.loads(action_node.data)
    src_doc = task_data['doc']
    doc = frappe.get_doc(src_doc["doctype"], src_doc["name"])

    init_data = doc.get(action_data["field"])
    print(init_data)

    target_handle_id = "no"
    if action_data['scope'] == "root":
        print("root scope", action_data['comparison'])
        if action_data['comparison'] == "equal":
            print("equal comparison", doc.get(action_data["field"]), action_data['value'])
            if str(doc.get(action_data["field"])).strip() == str(action_data['value']).strip():
                print("yeah equal")
                target_handle_id = "yes"

    return {
        "result": {
            **task_data
        },
        "source_handle_id": target_handle_id
    }


# processing functions
def create_new_task(data, target_id, after=datetime.now(), parent_task_name="", info=None):
    return {
        "doctype": "Funnel Task",
        "data": data,
        "trigger_after": str(after),
        "target_node_id": target_id,
        "execution_status": "pending",
        "parent_task": parent_task_name,
        "info": json.dumps(info, default=str) if info else None
    }


def update_task_status(task, status, result=None):
    task = frappe.get_doc("Funnel Task", task["name"])
    task.execution_status = status
    if result:
        task.result = json.dumps(result, default=str)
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
        if action_node.type == "Set Value":
            return_data = set_value_action(action_node, task_data)
        elif action_node.type == "Wait":
            return_data = wait_action(action_node, task_data)
        elif action_node.type == "Increment":
            return_data = increment_action(action_node, task_data)
        elif action_node.type == "Conditional":
            return_data = conditional_action(action_node, task_data)
        else:
            return update_task_status(task, "failed", {
                "error": "Action type not handled:" + action_node.type
            })
    except Exception as e:
        return update_task_status(task, "failed", {
            "error": str(e)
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
        new_task = create_new_task(result, action_node.id, execute_after, task.name, info=info)
        frappe.get_doc(json.loads(json.dumps(new_task, default=str))).insert()


def on_cron_trigger():
    # get all pending tasks
    pending_tasks = get_all_pending_tasks()
    for task in pending_tasks:
        execute_task(task)
    return


@frappe.whitelist()
def trigger_cron():
    on_cron_trigger()
    return "done"
