import json
import traceback

import frappe
import json
import uuid
from nextai.funnel.doctype.funnel_task import task_states, node_names
from nextai.funnel.doctype.funnel_task.awaiting_actions.on_email_reply import on_email_reply
from nextai.funnel.doctype.funnel_task.awaiting_actions.on_email_seen import on_email_seen
from nextai.funnel.doctype.funnel_task.funnel_task import set_funnel_user, queue_execute_pending_tasks
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task, update_task_status
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import get_action_nodes_from_trigger, \
    get_action_node_from_id
from nextai.funnel.doctype.funnel_task.utils.logger import debug
from nextai.funnel.doctype.funnel_task.utils.update_workflow import update_workflow


@frappe.whitelist(allow_guest=True)
def get_trigger_list():
    values = {"doctype": "CN PW Whatsapp Message"}

    # TODO reduce un necessary json extract
    nodes = frappe.db.sql(
        """
            SELECT *, JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.name_of_action')) as name_of_action
            FROM `tabFunnel Definition`
            WHERE `element_type` = 'Trigger' 
            AND parenttype = 'Funnel Published' 
            AND parent IN (
                SELECT name 
                FROM `tabFunnel Published`
                WHERE published = 1
            )
            AND type = 'personal_whatsapp_message_action_trigger'
        """,
        values=values,
        as_dict=1,
    )
    return nodes

# nextai.funnel.doctype.funnel_task.triggers.personal_whatsapp_message_action_trigger.trigger
@frappe.whitelist()
def trigger(definition_name,docname,variables=None,):
    user_id = frappe.session.user
    set_funnel_user()

    if variables is None:
        variables = {}


    if type(variables) is str:
        variables = json.loads(variables)


    session_id =  str(uuid.uuid4())
    trigger_doc = frappe.get_doc("Funnel Definition", definition_name)
    published_funnel = frappe.get_doc("Funnel Published", trigger_doc.parent)
    definition_data = json.loads(trigger_doc.data)
    doctype = "CN PW Whatsapp Message"
    doc = frappe.get_doc(doctype, docname)
    contact = doc.user_id
    contact_deatils = frappe.get_doc("CN PW Contact", contact)
    group = doc.group_id
    group_details = frappe.get_doc("CN PW Whatsapp Group", group)
    variables["doc"] = doc.as_dict()
    variables["contact"] = contact_deatils.as_dict()
    variables["group"] = group_details.as_dict()
    if definition_data.get("open_chatnext_assistant") == 1:
        variables["session_id"] = session_id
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

    

    variables = {
        "event": "chatnext_trigger",
        "user_id": user_id,
        "trigger_user_id": user_id,
        **variables,
    }
    
    workflow = frappe.get_doc(
    {
        "doctype": "Funnel Workflow",
        "funnel": trigger_doc.parent,
        "variables": json.dumps(variables, default=str),
    }
    )
    workflow.insert(ignore_permissions=True)
    workflow.reload()
    actions = get_action_nodes_from_trigger(trigger_doc.id)

    for action_node in actions:
        create_new_task(workflow.name, action_node.id, trigger_doc.id, "")
    if len(actions):
        queue_execute_pending_tasks()
    if definition_data.get("open_chatnext_assistant") == 1:
        return {"session_id": session_id}
    return {}
