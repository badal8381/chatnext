# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt
import json
import time
import traceback
from datetime import datetime
from hashlib import blake2b

import frappe
from frappe.model.document import Document
from nextai.funnel.doctype.funnel.funnel_user import check, get_funnel_user_id
from . import task_states
from .utils.create_update_task import update_task_status, create_new_task
from .utils.format_with_variables import format_with_variables
from .utils.get_action_nodes import (
    get_action_node_from_id,
    get_next_action_nodes_with_source_handle_id,
    get_next_action_nodes,
    ON_ERROR_HANDLE_NAME,
)
from .utils.get_pending_tasks import get_all_pending_tasks
from .utils.logger import error
from .utils.update_workflow import update_workflow


class FunnelTask(Document):

    def execute(self):
        execute_task(self)

    def autoname(self):
        try:
            site_hash = blake2b(digest_size=8)
            site_hash.update(bytes(str(self.target_node_id), "utf-8"))
            if self.parent_task:
                hash_part = self.parent_task.split("_")[-1]
                if hash_part:
                    site_hash.update(bytes(str(hash_part), "utf-8"))
            task_hash = site_hash.hexdigest()
            task_name = str(self.workflow) + "_" + str(task_hash)
            self.name = task_name
        except:
            pass


def execute_custom_action_node(action_node, variables):
    node_doc = frappe.get_doc("Funnel Node", action_node.type)

    if not node_doc:
        raise Exception("No node found with id:" + action_node.type)

    if not node_doc.get("is_custom"):
        raise Exception("Node is not custom node:" + node_doc.name)

    python_function_dotted_path = node_doc.get("python_function_dotted_path")
    if not python_function_dotted_path:
        raise Exception("No python function defined for node:" + node_doc.name)

    try:
        return frappe.call(
            python_function_dotted_path, action_node=action_node, variables=variables
        )
    except Exception as e:
        raise Exception("Error executing custom node:" + str(e))


def execute_node(action_node, variables):
    funnel_node = frappe.get_doc("Funnel Node", action_node.type)

    if variables.get("contact_name") and funnel_node.is_chatbot_node:
        contact_name = variables.get("contact_name")
        contact_doc = frappe.get_doc("Contact", contact_name)
        if contact_doc:
            if contact_doc.chatbot_disabled:
                return {
                    "skip_task_creation": True,
                    "mark_as_cancelled": True,
                }

    if funnel_node.is_custom:
        return execute_custom_action_node(action_node, variables)
    action_node_name = action_node.type.lower()
    return frappe.call(
        f"nextai.funnel.doctype.funnel_task.actions.{action_node_name}.{action_node_name}",
        action_node=action_node, variables=variables
    )


def execute_task(task):
    try:
        task = frappe.get_doc("Funnel Task", task.get("name")).as_dict()
        if task.execution_status != task_states.PENDING:
            return
    except:
        pass

    exec_start_time = datetime.now()
    exec_delays = []
    update_task_status(task, task_states.EXECUTING)

    target_node_id = task.target_node_id

    return_data = {}
    has_tasks_to_execute = False
    try:
        # get variables from workflow data
        variables = {}
        if not task.workflow:
            raise Exception("No workflow found for task:" + task.name)

        workflow_doc = frappe.get_doc("Funnel Workflow", task.workflow)
        if workflow_doc.variables:
            variables = json.loads(workflow_doc.variables)

        variables["workflow_name"] = workflow_doc.name
        variables["task_name"] = task.name

        # get node data
        action_nodes = get_action_node_from_id(target_node_id)
        if not len(action_nodes):
            raise Exception("No action found with id:" + target_node_id)

        action_node = action_nodes[0]

        try:
            if variables.get("doc"):
                variables["doc"] = frappe.get_doc(
                    variables["doc"]["doctype"], variables["doc"]["name"]
                ).as_dict()
        except:
            pass

        prev_user = frappe.session.user
        try:
            exec_delays.append((datetime.now() - exec_start_time).total_seconds())

            # execute node as user
            node_data = json.loads(action_node.data)
            if node_data.get("execute_current_node_as_user"):
                execute_user = format_with_variables(
                    node_data["execute_current_node_as_user"], variables
                )
                if execute_user:
                    frappe.session.user = execute_user
            elif variables.get("execute_current_workflow_as_user"):
                execute_user = variables["execute_current_workflow_as_user"]
                if execute_user:
                    frappe.session.user = execute_user
            return_data = execute_node(action_node, variables)

            # reset to prev user
            frappe.session.user = prev_user
            exec_delays.append((datetime.now() - exec_start_time).total_seconds())
            node_data = frappe.parse_json(action_node.data)
            variable_path_for_output = node_data.get("variable_path_for_output")
            if variable_path_for_output:
                variables[variable_path_for_output] = return_data.get("result")
            update_workflow(task.workflow, variables)
        except Exception as e:
            # reset to prev user
            frappe.session.user = prev_user
            # on exec error - try to run error flow then raise same error for the error handler
            action_nodes = get_next_action_nodes_with_source_handle_id(
                target_node_id, ON_ERROR_HANDLE_NAME
            )
            if len(action_nodes):
                variables['error'] = str(e)
                update_workflow(task.workflow, variables)
                # create new tasks
                for action_node in action_nodes:
                    create_new_task(
                        task.workflow,
                        action_node.id,
                        target_node_id,
                        task.name,
                        task_info={
                            "error": str(e),
                            "parent_exec_delays": exec_delays,
                        },
                        target_node_name=action_node.type,
                        target_node=action_node,
                    )
                has_tasks_to_execute = True
            raise e

    except Exception as e:
        exec_trace = str(traceback.format_exc()).split("\n")
        stack_trace = traceback.format_stack()
        exec_delays.append((datetime.now() - exec_start_time).total_seconds())
        return update_task_status(
            task,
            task_states.FAILED,
            {
                "error": str(e),
                "exec_trace": exec_trace,
                "stack_trace": stack_trace,
                "exec_delays": exec_delays,
            },
        )

    result = return_data.get("result") or None
    # execute_after = return_data.get("execute_after") or datetime.now()
    task_info = return_data.get("task_info") or None
    source_handle_id = return_data.get("source_handle_id") or None
    skip_task_creation = return_data.get("skip_task_creation") or False
    skip_task_update = return_data.get("skip_task_update") or False
    mark_as_cancelled = return_data.get("mark_as_cancelled") or False

    exec_delays.append((datetime.now() - exec_start_time).total_seconds())
    if not skip_task_update:
        new_state = (
            task_states.CANCELLED if mark_as_cancelled else task_states.COMPLETED
        )
        update_task_status(
            task, new_state, {"exec_result": result, "exec_delays": exec_delays}
        )

    if skip_task_creation:
        return False

    # get next following actions
    next_action_nodes = []
    if source_handle_id:
        next_action_nodes = get_next_action_nodes_with_source_handle_id(
            target_node_id, source_handle_id
        )
    else:
        next_action_nodes = get_next_action_nodes(target_node_id)
    # create new tasks
    exec_delays.append((datetime.now() - exec_start_time).total_seconds())
    for action_node in next_action_nodes:
        try:
            updated_task_info = {**task_info, "parent_exec_delays": exec_delays}
        except Exception as e:
            updated_task_info = {
                "task_info": task_info,
                "parent_exec_delays": exec_delays,
            }
        create_new_task(
            task.workflow,
            action_node.id,
            target_node_id,
            task.name,
            task_info=updated_task_info,
            target_node_name=action_node.type,
            target_node=action_node,
        )
        # , after=execute_after)

    has_tasks_to_execute = has_tasks_to_execute or len(
        next_action_nodes
    )  # and not return_data.get("execute_after")
    return has_tasks_to_execute


def queue_execute_pending_tasks(at_front=False):
    try:
        # queue with only 1s delay
        cache = frappe.cache()
        last_task_queued_time = cache.get("last_funnel_tasks_task_queued_time")
        if last_task_queued_time:
            last_task_queued_time = float(last_task_queued_time)
            if time.time() - last_task_queued_time < 1:
                return

        cache.set("last_funnel_tasks_task_queued_time", time.time())
    except:
        pass

    queue_name = "long"
    try:
        if (
                frappe.get_site_config()
                        .get("workers")
                        .get("funnel")
                        .get("background_workers")
        ):
            queue_name = "funnel"
    except:
        pass

    frappe.enqueue(
        "nextai.funnel.doctype.funnel_task.funnel_task.execute_all_pending_tasks",
        queue='long',
        is_async=True,
        timeout=3600,
        at_front=at_front,
    )


def set_funnel_user():
    has_funnel_user = check()
    if not has_funnel_user:
        raise Exception("Funnel user not found")
    frappe.session.user = get_funnel_user_id()


def get_finished_workflows():
    values = {}
    workflows = frappe.db.sql(
        """
        select *  from `tabFunnel Workflow`
            where status = 'running'
            and name not in (select workflow
                from `tabFunnel Task`
                where execution_status != 'completed'
                    and execution_status != 'cancelled'
                    and execution_status != 'failed')
        """,
        values=values,
        as_dict=1,
    )
    return workflows


def execute_all_pending_tasks():
    try:
        set_funnel_user()
        frappe.db.commit()
        has_executed = False
        MAX_LOOP_COUNT = 10
        loop_count = 0
        for priority in [0, 1, 2]:
            pending_tasks = get_all_pending_tasks(priority=priority)
            while len(pending_tasks) and loop_count <= MAX_LOOP_COUNT:
                loop_count += 1
                has_executed = True
                for task in pending_tasks:
                    execute_task(task)
                frappe.db.commit()
                pending_tasks = get_all_pending_tasks(priority=priority)
        if has_executed:
            queue_execute_pending_tasks()

        workflows = get_finished_workflows()
        for workflow in workflows:
            update_workflow(workflow.name, status="finished")

    except Exception as e:
        error(str(e))


def on_cron_trigger():
    queue_execute_pending_tasks(True)
