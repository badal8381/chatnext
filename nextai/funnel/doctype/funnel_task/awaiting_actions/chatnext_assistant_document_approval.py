import json
import uuid

import frappe

from nextai.funnel.doctype.funnel_task import task_states
from nextai.funnel.doctype.funnel_task.funnel_task import (
    queue_execute_pending_tasks,
    set_funnel_user,
    create_new_task,
)
from nextai.funnel.doctype.funnel_task.utils.create_update_task import (
    update_task_status,
)
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import (
    get_next_action_nodes_with_source_handle_id,
)


# nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_assistant_document_approval.get_approve_reject_list
@frappe.whitelist()
def get_approve_reject_list(doc_type: str, doc_name: str):
    user_id = frappe.session.user
    values = {"doctype": doc_type, "docname": doc_name, "userid": user_id}
    fields = frappe.db.sql(
        """
        select
            name, required_fields
        from `tabCN Doc Approval`
        where
            doc_type = %(doctype)s and
            doc_name = %(docname)s and 
            status = 'pending' and 
            ((use_role = 0 and user = %(userid)s) or 
            (use_role = 1 and role in (
                select role from `tabHas Role`
                where
                    parenttype = 'user' and parent = %(userid)s
            )))
        """,
        values=values,
        as_dict=1,
    )
    return fields


# nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_assistant_document_approval.approve_reject
@frappe.whitelist()
def approve_reject(docname: str, approved: bool):
    user_id = frappe.session.user
    doc = frappe.get_doc("CN Doc Approval", docname)
    if doc.user != user_id:
        if (
            len(
                frappe.get_all(
                    "Has Role",
                    filters={"parent": user_id, "parenttype": "user", "role": doc.role},
                )
            )
            == 0
        ):
            raise frappe.PermissionError(
                frappe._(f"You cannot approve or reject this {doc.user} {user_id}")
            )
    if doc.status != "pending":
        raise frappe.ValidationError(frappe._(f"This is already {doc.status}"))

    doc.status = "approved" if approved else "rejected"
    doc.save(ignore_permissions=True)

    funnel_task = frappe.get_doc("Funnel Task", doc.task)

    set_funnel_user()

    # execute next nodes
    actions = get_next_action_nodes_with_source_handle_id(
        funnel_task.target_node_id, doc.status
    )

    update_task_status(
        funnel_task.name,
        task_states.COMPLETED,
        f"{doc.doc_type}({doc.doc_name}) {doc.status} by {user_id}",
    )

    funnel_workflow = frappe.get_doc("Funnel Workflow", funnel_task.workflow)
    workflow_variables = json.loads(funnel_workflow.variables)
    session_id = None
    if len(actions) > 0 and doc.open_chatnext_assistant:
        session_id = workflow_variables.get("session_id") or str(uuid.uuid4())
        conversation = frappe.get_doc(
            {
                "doctype": "CNA Conversation",
                "status": "default",
                "user": user_id,
                "session": session_id,
                "id": str(uuid.uuid4()),
                "author": "Bot",
                "message_type": "Loader",
                "message": "Fetching data...",
            }
        )
        conversation.insert(ignore_permissions=True)

    funnel_workflow.variables = json.dumps(
        {
            **workflow_variables,
            "event": "chatnext_trigger",
            "session_id": session_id,
            "user_id": user_id,
            "trigger_user_id": user_id,
        }
    )
    funnel_workflow.save(ignore_permissions=True)

    for action_node in actions:
        create_new_task(
            funnel_task.workflow, action_node.id, funnel_task.target_node_id, ""
        )

    queue_execute_pending_tasks()

    return {"session": session_id}
