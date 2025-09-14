import json
import uuid

import frappe
from nextai.funnel.doctype.funnel_task import task_states, action_return_keys
from nextai.funnel.doctype.funnel_task.utils.create_update_task import (
    update_task_status,
)
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)


def chatnext_assistant_multi_actions(action_node, variables):
    action_data = json.loads(action_node.data)

    target_doc_type = action_data["doctype"]
    target_doc_name = action_data["doc_variable"]
    target_user_data = action_data["user_data"]
    open_chatnext_assistant = action_data.get("open_chatnext_assistant")
    post_action_creation_message = action_data.get("postActionCreationMessage")
    options_list = [item['option'] for item in action_data.get('buttons', [])]
    options_list_str = json.dumps(options_list)

    target_user_data = format_with_variables(target_user_data, variables)
    target_doc_name = format_with_variables(target_doc_name, variables)
    task_name = variables["task_name"]

    new_todo_doc = frappe.new_doc("ToDo")
    new_todo_doc.description = f"Action Required for {target_doc_type} {target_doc_name}"
    new_todo_doc.custom_approval_type = "Multi Actions"
    new_todo_doc.reference_type = target_doc_type
    new_todo_doc.reference_name = target_doc_name
    new_todo_doc.status = "Open"
    new_todo_doc.custom_funnel_task = task_name
    new_todo_doc.custom_doctype_actions = options_list_str
    new_todo_doc.custom_open_chatnext_assistant_on_action = bool(open_chatnext_assistant)
    if frappe.db.exists("User", target_user_data):
        new_todo_doc.allocated_to = target_user_data
    else:
        new_todo_doc.role = target_user_data

    new_todo_doc.save(ignore_permissions=True)

    if frappe.db.exists('User', target_user_data):
        target_users = [target_user_data]
    else:
        user_roles = frappe.get_all(
            "Has Role",
            filters={"role": target_user_data, "parenttype": "user"},
            fields=["parent"],
        )
        target_users = [ur.parent for ur in user_roles]

    # share doc
    if not action_data.get('do_not_assign') and target_user_data not in ["System Manager", 'Administrator']:
        user_id = frappe.session.user
        frappe.session.user = 'Administrator'
        for _target_user in target_users:
            if frappe.db.exists("DocShare", {"user": _target_user, "share_doctype": target_doc_type, "share_name": target_doc_name, "read": 1}):
                continue
            share_doc = frappe.new_doc("DocShare")
            share_doc.user = _target_user
            share_doc.share_doctype = target_doc_type
            share_doc.share_name = target_doc_name
            share_doc.read = 1
            share_doc.save(ignore_permissions=True)
        frappe.session.user = user_id

    frappe.enqueue(
        "frappe.desk.doctype.notification_log.notification_log.make_notification_logs",
        enqueue_after_commit=True,
        users=target_users,
        now=False,
        doc={
            "type": "Share",
            "document_type": target_doc_type,
            "subject": f"Action Required for {target_doc_type} {target_doc_name}",
            "document_name": target_doc_name,
            "from_user": frappe.session.user,
        },
    )

    if open_chatnext_assistant:
        if post_action_creation_message:
            session_id = variables.get("session_id")
            conversation = frappe.get_doc(
                {
                    "doctype": "CNA Conversation",
                    "status": "default",
                    "user": variables.get("user_id"),
                    "session": session_id,
                    "workflow": variables.get("workflow_name"),
                    "id": str(uuid.uuid4()),
                    "author": "Bot",
                    "message_type": 'Text',
                    "message": str(post_action_creation_message),
                }
            )
            conversation.insert()

    update_task_status(task_name, status=task_states.AWAITING_TRIGGER)

    return {
        action_return_keys.skip_task_creation: True,
        action_return_keys.skip_task_update: True
    }
