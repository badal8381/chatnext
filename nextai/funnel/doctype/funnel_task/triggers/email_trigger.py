import json
import traceback

import frappe
from nextai.funnel.doctype.funnel_task import task_states, node_names
from nextai.funnel.doctype.funnel_task.awaiting_actions.on_email_reply import on_email_reply
from nextai.funnel.doctype.funnel_task.awaiting_actions.on_email_seen import on_email_seen
from nextai.funnel.doctype.funnel_task.funnel_task import set_funnel_user, queue_execute_pending_tasks
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task, update_task_status
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import get_action_nodes_from_trigger, \
    get_action_node_from_id
from nextai.funnel.doctype.funnel_task.utils.logger import debug
from nextai.funnel.doctype.funnel_task.utils.update_workflow import update_workflow


def get_awaiting_email_tasks(funnel_email_id, order_by="creation", desc=1):
    values = {
        'funnel_email_id': funnel_email_id,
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
                    JSON_UNQUOTE(JSON_EXTRACT(`variables`, '$.funnel_email_id')) = %(funnel_email_id)s
            )
        ORDER BY
            %(order_by)s %(desc)s
    """, values=values, as_dict=1)
    return nodes


def get_all_email_triggers():
    values = {}
    nodes = frappe.db.sql("""
        SELECT *
        FROM `tabFunnel Definition`
        WHERE type = 'email_trigger'  
        and parenttype = 'Funnel Published' 
        and parent in (
            SELECT name
            FROM `tabFunnel Published`
            WHERE published = 1
        )
    """, values=values, as_dict=1)
    return nodes


def email_trigger(email_doc):
    # print("resolve_awaiting_email_tasks", email_doc.as_dict())
    sender = email_doc.sender

    contact_doc = frappe.get_doc("Contact", {
        "email_id": email_doc.sender,
    })
    if not contact_doc:
        return

    triggers = get_all_email_triggers()

    for trigger in triggers:
        # emailIds
        trigger_data = json.loads(trigger.data)
        target_emails_str: str = trigger_data.get("emailIds", '')
        if target_emails_str:
            target_emails = [e.strip() for e in target_emails_str.split(',')]
            if sender not in target_emails:
                continue

        data = {
            "trigger_doc_name": email_doc.name,
            "event": "after_insert",
            "contact_name": contact_doc.name,
            "funnel_email_id": sender,
            "last_email_doc_name": email_doc.name,
            "last_email_data": email_doc.as_dict(),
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
    if len(triggers):
        queue_execute_pending_tasks()


def resolve_awaiting_email_tasks(email_doc):
    # print("resolve_awaiting_email_tasks", email_doc.as_dict())
    sender = email_doc.sender

    tasks = get_awaiting_email_tasks(sender, desc=0)
    if len(tasks):
        for task in tasks:
            # this would execute only once
            no_matched_action = False
            try:
                # execute task
                action_node = get_action_node_from_id(task.target_node_id)[0]

                workflow_name = task.workflow
                workflow_doc = frappe.get_doc("Funnel Workflow", workflow_name)
                variables = frappe.parse_json(workflow_doc.variables)
                try:
                    contact_doc = frappe.get_doc("Contact", {
                        "email_id": email_doc.sender,
                    })
                    variables['contact_name'] = contact_doc.name
                except:
                    pass

                if action_node.type == node_names.on_email_reply:
                    on_email_reply(action_node, task, email_doc.as_dict(), variables)
                else:
                    no_matched_action = True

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
            if not no_matched_action:
                break
    else:
        # # check if chatbot enabled and need to proceed
        # if contact_doc.chatbot_disabled:
        #     return
        email_trigger(email_doc)


def update_contact(doc):
    sender_emails = [e.strip() for e in doc.sender.split(",") if e.strip()]
    recipient_emails = [e.strip() for e in doc.recipients.split(",") if e.strip()]
    all_emails = sender_emails + recipient_emails
    contacts = frappe.get_all("Contact", fields=["name"], filters={"email_id": ["in", all_emails]})
    for contact in contacts:
        try:
            contact_doc = frappe.get_doc("Contact", contact.name)
            contact_doc.custom_last_email_interaction_time = doc.creation
            contact_doc.save()
            frappe.db.commit()
        except:
            pass


def on_email_marked_as_read(email_doc):
    # print("resolve_awaiting_email_tasks", email_doc.as_dict())
    sender = email_doc.sender
    tasks = get_awaiting_email_tasks(sender, desc=0)
    if len(tasks):
        for task in tasks:
            # this would execute only once
            no_matched_action = False
            try:
                # execute task
                action_node = get_action_node_from_id(task.target_node_id)[0]

                workflow_name = task.workflow
                workflow_doc = frappe.get_doc("Funnel Workflow", workflow_name)
                variables = frappe.parse_json(workflow_doc.variables)
                try:
                    contact_doc = frappe.get_doc("Contact", {
                        "email_id": email_doc.sender,
                    })
                    variables['contact_name'] = contact_doc.name
                except:
                    pass

                if action_node.type == node_names.on_email_seen:
                    on_email_seen(action_node, task, email_doc.as_dict(), variables)
                else:
                    no_matched_action = True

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
            if not no_matched_action:
                break


def on_new_email_updated(doc, event):
    # check of if marked as read
    try:
        prev_doc = doc.get_doc_before_save()
        if prev_doc and doc.read_by_recipient and not prev_doc.read_by_recipient:
            on_email_marked_as_read(doc)
    except:
        pass


def on_new_email_created(doc, event):
    try:
        update_contact(doc)
    except:
        pass

    # return if outgoing message
    if doc.get("sent_or_received") != "Received":
        return

    try:
        set_funnel_user()
        resolve_awaiting_email_tasks(doc)
    except Exception as e:
        debug(str(e))
