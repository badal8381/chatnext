# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt
import json
import time
import traceback
from datetime import datetime
from hashlib import blake2b

import frappe
from frappe.model.document import Document

from nextai.funnel.doctype.funnel.funnel_user import check, funnel_user_id
from nextai.funnel.doctype.funnel_task.actions.add_comment import add_comment
from nextai.funnel.doctype.funnel_task.actions.add_tags_to_doc import add_tags_to_doc
from nextai.funnel.doctype.funnel_task.actions.assign_user import set_assign_user
from nextai.funnel.doctype.funnel_task.actions.chatnext_assistant_close_modal import (
    chatnext_assistant_close_modal,
)
from nextai.funnel.doctype.funnel_task.actions.chatnext_assistant_ui_action import (
    chatnext_assistant_ui_action,
)
from nextai.funnel.doctype.funnel_task.actions.create_doctype import create_doctype
from nextai.funnel.doctype.funnel_task.actions.create_google_meet_link import (
    create_google_meet_link,
)
from nextai.funnel.doctype.funnel_task.actions.create_print_file import (
    create_print_file,
)
from nextai.funnel.doctype.funnel_task.actions.data_to_doc import data_to_doc
from nextai.funnel.doctype.funnel_task.actions.exec_python import exec_python
from nextai.funnel.doctype.funnel_task.actions.file_to_ocr import file_to_ocr
from nextai.funnel.doctype.funnel_task.actions.frappe_exec_dotted_path import (
    frappe_exec_dotted_path,
)
from nextai.funnel.doctype.funnel_task.actions.on_whatsapp_reply import (
    on_whatsapp_reply,
)
from nextai.funnel.doctype.funnel_task.actions.send_audio_message_whatsapp import (
    send_audio_message_whatsapp,
)
from nextai.funnel.doctype.funnel_task.actions.send_fb_conversion_offline import (
    send_fb_conversion_offline,
)
from nextai.funnel.doctype.funnel_task.actions.send_fb_conversion_wa import (
    send_fb_conversion_wa,
)
from nextai.funnel.doctype.funnel_task.actions.send_file_message_whatsapp import (
    send_file_message_whatsapp,
)
from nextai.funnel.doctype.funnel_task.actions.send_image_message_whatsapp import (
    send_image_message_whatsapp,
)
from nextai.funnel.doctype.funnel_task.actions.send_mail import send_mail
from nextai.funnel.doctype.funnel_task.actions.send_message_whatsapp import (
    send_message_whatsapp,
)
from nextai.funnel.doctype.funnel_task.actions.send_notification import (
    send_notification,
)
from nextai.funnel.doctype.funnel_task.actions.send_template_whatsapp import (
    send_template_whatsapp,
)
from nextai.funnel.doctype.funnel_task.actions.send_video_message_whatsapp import (
    send_video_message_whatsapp,
)
from nextai.funnel.doctype.funnel_task.actions.text_intent_detection import (
    text_intent_detection,
)
from nextai.funnel.doctype.funnel_task.actions.update_doctype import update_doctype
from nextai.funnel.doctype.funnel_task.actions.var_filter import var_filter
from nextai.funnel.doctype.funnel_task.actions.wait_node import wait_node
from nextai.funnel.doctype.funnel_task.actions.whatsapp_question_boolean import (
    whatsapp_question_boolean,
)
from nextai.funnel.doctype.funnel_task.actions.whatsapp_question_email import (
    whatsapp_question_email,
)
from nextai.funnel.doctype.funnel_task.actions.whatsapp_question_file import (
    whatsapp_question_file,
)
from nextai.funnel.doctype.funnel_task.actions.whatsapp_question_image import (
    whatsapp_question_image,
)
from nextai.funnel.doctype.funnel_task.actions.whatsapp_question_mobile import (
    whatsapp_question_mobile,
)
from nextai.funnel.doctype.funnel_task.actions.whatsapp_question_raw import (
    whatsapp_question_raw,
)
from nextai.funnel.doctype.funnel_task.actions.whatsapp_question_single_choice import (
    whatsapp_question_single_choice,
)
from nextai.funnel.doctype.funnel_task.actions.whatsapp_question_video import (
    whatsapp_question_video,
)
from . import node_names
from . import task_states
from .actions.call_api import call_api
from .actions.chatgpt_message import chatgpt_message
from .actions.chatgpt_multi_prompt import chatgpt_multi_prompt
from .actions.chatnext_assistant_ai_qa_agent import chatnext_assistant_ai_qa_agent
from .actions.chatnext_assistant_document_approval import (
    chatnext_assistant_document_approval,
)
from .actions.chatnext_assistant_form_question import chatnext_assistant_form_question
from .actions.chatnext_assistant_message import chatnext_assistant_message
from .actions.chatnext_assistant_multi_actions import (
    chatnext_assistant_multi_actions,
)
from .actions.chatnext_assistant_question_single_choice import (
    chatnext_assistant_question_single_choice,
)
from .actions.chatnext_assistant_show_file import chatnext_assistant_show_file
from .actions.chatnext_assistant_text_question import chatnext_assistant_text_question
from .actions.create_funnel_trigger_link import (
    create_funnel_trigger_link,
)
from .actions.on_email_reply import on_email_reply
from .actions.on_email_seen import on_email_seen
from .actions.personal_whatsapp_add_members_to_group import (
    personal_whatsapp_add_members_to_group,
)
from .actions.personal_whatsapp_create_group import personal_whatsapp_create_group
from .actions.personal_whatsapp_leave_group import personal_whatsapp_leave_group
from .actions.personal_whatsapp_remove_members_from_group import (
    personal_whatsapp_remove_members_from_group,
)
from .actions.personal_whatsapp_select_session import personal_whatsapp_select_session
from .actions.personal_whatsapp_send_media_file import (
    personal_whatsapp_send_media_file,
)
from .actions.personal_whatsapp_send_message import personal_whatsapp_send_message
from .actions.personal_whatsapp_send_poll import personal_whatsapp_send_poll
from .actions.reply_to_mail import reply_to_mail
from .actions.send_bulk_mail import send_bulk_mail
from .actions.set_chatbot_status import set_chatbot_status
from .actions.split_array import split_array
from .actions.stop_current_workflow import stop_current_workflow
from .actions.trigger_funnel import trigger_funnel
from .actions.wait_for_nodes_to_complete import wait_for_nodes_to_complete
from .actions.wait_till_date import wait_till_date
from .actions.whatsapp_question_ai_qa_agent import whatsapp_question_ai_qa_agent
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
    match action_node.type:
        case node_names.wait_node:
            return wait_node(action_node, variables)
        case node_names.var_filter:
            return var_filter(action_node, variables)
        case node_names.send_mail:
            return send_mail(action_node, variables)
        case node_names.send_bulk_mail:
            return send_bulk_mail(action_node, variables)
        case node_names.send_template_whatsapp:
            return send_template_whatsapp(action_node, variables)
        case node_names.send_message_whatsapp:
            return send_message_whatsapp(action_node, variables)
        case node_names.send_image_message_whatsapp:
            return send_image_message_whatsapp(action_node, variables)
        case node_names.send_audio_message_whatsapp:
            return send_audio_message_whatsapp(action_node, variables)
        case node_names.send_file_message_whatsapp:
            return send_file_message_whatsapp(action_node, variables)
        case node_names.send_video_message_whatsapp:
            return send_video_message_whatsapp(action_node, variables)
        case node_names.exec_python:
            return exec_python(action_node, variables)
        case node_names.frappe_exec_dotted_path:
            return frappe_exec_dotted_path(action_node, variables)
        case node_names.on_whatsapp_reply:
            return on_whatsapp_reply(action_node, variables)
        case node_names.on_email_reply:
            return on_email_reply(action_node, variables)
        case node_names.on_email_seen:
            return on_email_seen(action_node, variables)
        case node_names.reply_to_mail:
            return reply_to_mail(action_node, variables)
        case node_names.create_doctype:
            return create_doctype(action_node, variables)
        case node_names.update_doctype:
            return update_doctype(action_node, variables)
        case node_names.whatsapp_question_single_choice:
            return whatsapp_question_single_choice(action_node, variables)
        case node_names.whatsapp_question_boolean:
            return whatsapp_question_boolean(action_node, variables)
        case node_names.whatsapp_question_mobile:
            return whatsapp_question_mobile(action_node, variables)
        case node_names.whatsapp_question_raw:
            return whatsapp_question_raw(action_node, variables)
        case node_names.whatsapp_question_email:
            return whatsapp_question_email(action_node, variables)
        case node_names.text_intent_detection:
            return text_intent_detection(action_node, variables)
        case node_names.create_print_file:
            return create_print_file(action_node, variables)
        case node_names.file_to_ocr:
            return file_to_ocr(action_node, variables)
        case node_names.data_to_doc:
            return data_to_doc(action_node, variables)
        case node_names.whatsapp_question_file:
            return whatsapp_question_file(action_node, variables)
        case node_names.whatsapp_question_video:
            return whatsapp_question_video(action_node, variables)
        case node_names.whatsapp_question_image:
            return whatsapp_question_image(action_node, variables)
        case node_names.whatsapp_question_audio:
            return whatsapp_question_image(action_node, variables)
        case node_names.set_chatbot_status:
            return set_chatbot_status(action_node, variables)
        case node_names.stop_current_workflow:
            return stop_current_workflow(action_node, variables)
        case node_names.trigger_funnel:
            return trigger_funnel(action_node, variables)
        case node_names.whatsapp_question_ai_qa_agent:
            return whatsapp_question_ai_qa_agent(action_node, variables)
        case node_names.set_assign_user:
            return set_assign_user(action_node, variables)
        case node_names.add_comment:
            return add_comment(action_node, variables)
        case node_names.send_notification:
            return send_notification(action_node, variables)
        case node_names.send_fb_conversion_offline:
            return send_fb_conversion_offline(action_node, variables)
        case node_names.send_fb_conversion_wa:
            return send_fb_conversion_wa(action_node, variables)
        case node_names.chatnext_assistant_form_question:
            return chatnext_assistant_form_question(action_node, variables)
        case node_names.chatnext_assistant_message:
            return chatnext_assistant_message(action_node, variables)
        case node_names.chatnext_assistant_ui_action:
            return chatnext_assistant_ui_action(action_node, variables)
        case node_names.chatnext_assistant_text_question:
            return chatnext_assistant_text_question(action_node, variables)
        case node_names.chatnext_assistant_question_single_choice:
            return chatnext_assistant_question_single_choice(action_node, variables)
        case node_names.chatnext_assistant_close_modal:
            return chatnext_assistant_close_modal(action_node, variables)
        case node_names.add_tags_to_doc:
            return add_tags_to_doc(action_node, variables)
        case node_names.create_google_meet_link:
            return create_google_meet_link(action_node, variables)
        case node_names.call_api:
            return call_api(action_node, variables)
        case node_names.split_array:
            return split_array(action_node, variables)
        case node_names.chatgpt_message:
            return chatgpt_message(action_node, variables)
        case node_names.chatgpt_multi_prompt:
            return chatgpt_multi_prompt(action_node, variables)
        case node_names.chatnext_assistant_ai_qa_agent:
            return chatnext_assistant_ai_qa_agent(action_node, variables)
        case node_names.chatnext_assistant_show_file:
            return chatnext_assistant_show_file(action_node, variables)
        case node_names.chatnext_assistant_document_approval:
            return chatnext_assistant_document_approval(action_node, variables)
        case node_names.wait_for_nodes_to_complete:
            return wait_for_nodes_to_complete(action_node, variables)
        case node_names.chatnext_assistant_multi_actions:
            return chatnext_assistant_multi_actions(action_node, variables)
        case node_names.wait_till_date:
            return wait_till_date(action_node, variables)
        case node_names.create_funnel_trigger_link:
            return create_funnel_trigger_link(action_node, variables)
        case node_names.personal_whatsapp_send_message:
            return personal_whatsapp_send_message(action_node, variables)
        case node_names.personal_whatsapp_create_group:
            return personal_whatsapp_create_group(action_node, variables)
        case node_names.personal_whatsapp_leave_group:
            return personal_whatsapp_leave_group(action_node, variables)
        case node_names.personal_whatsapp_remove_members_from_group:
            return personal_whatsapp_remove_members_from_group(action_node, variables)
        case node_names.personal_whatsapp_add_members_to_group:
            return personal_whatsapp_add_members_to_group(action_node, variables)
        case node_names.personal_whatsapp_send_poll:
            return personal_whatsapp_send_poll(action_node, variables)
        case node_names.personal_whatsapp_send_media_file:
            return personal_whatsapp_send_media_file(action_node, variables)
        case node_names.personal_whatsapp_select_session:
            return personal_whatsapp_select_session(action_node, variables)

    raise Exception("Action type not handled:" + action_node.type)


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
        queue=queue_name,
        is_async=True,
        timeout=3600,
        at_front=at_front,
    )


def set_funnel_user():
    has_funnel_user = check()
    if not has_funnel_user:
        raise Exception("Funnel user not found")
    frappe.session.user = funnel_user_id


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
