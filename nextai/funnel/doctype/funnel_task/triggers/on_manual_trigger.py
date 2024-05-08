import json

import frappe

from nextai.funnel.doctype.funnel_task.funnel_task import (
    create_new_task,
    queue_execute_pending_tasks,
    set_funnel_user,
)
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import (
    get_action_nodes_from_trigger,
)


# nextai.funnel.doctype.funnel_task.triggers.on_manual_trigger.trigger
@frappe.whitelist()
def trigger(trigger_name, doctype, doctype_name, variables=None):
    user_id = frappe.session.user
    if user_id != "Administrator":
        roles = frappe.get_roles(user_id)
        if "Funnel Manager" not in roles and "Funnel Admin" not in roles:
            return Response(
                json.dumps({"success": False, "data": None, "msg": "Permission error"}),
                status=400,
                mimetype="application/json",
            )

    if variables is None:
        variables = {}
    user_id = frappe.session.user
    set_funnel_user()
    trigger_doc = frappe.get_doc("Funnel Definition", trigger_name)
    actions = get_action_nodes_from_trigger(trigger_doc.id)
    published_funnel = frappe.get_doc("Funnel Published", trigger_doc.parent)
    doc = frappe.get_doc(doctype, doctype_name)
    variable_string = json.dumps(
        {
            "doc": doc.as_dict(),
            "event": "manual_trigger",
            "trigger_user_id": user_id,
            **variables,
        },
        default=str,
    )

    log_doc = frappe.get_doc(
        {
            "doctype": "Funnel Manual Execution Logs",
            "time_and_date": frappe.utils.now_datetime(),
            "funnel_definition": trigger_name,
            "variables": variable_string,
            "funnel": published_funnel.name,
        }
    )
    log_doc.insert(ignore_permissions=True)

    workflow = frappe.get_doc(
        {
            "doctype": "Funnel Workflow",
            "funnel": trigger_doc.parent,
            "variables": variable_string,
        }
    )
    workflow.insert(ignore_permissions=True)
    workflow.reload()
    for action_node in actions:
        create_new_task(
            workflow.name,
            action_node.id,
            trigger_doc.id,
            "",
            task_info={"trigger": "manual", "doctype": doctype, "name": doctype_name},
        )
    queue_execute_pending_tasks()
    return workflow
