import frappe

from nextai.funnel.doctype.funnel_task.funnel_task import create_new_task
from nextai.funnel.doctype.funnel_task.utils import get_actions_from_trigger


def get_doc_event_trigger_nodes(doctype, action):
    values = {
        'doctype': doctype,
        'action': action
    }
    nodes = frappe.db.sql("""
    SELECT *
        FROM `tabFunnel Definition`
        WHERE `element_type` = 'Trigger'
        and name = 'Document Event Trigger'
        and  JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.doctype')) = %(doctype)s
        and  JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.action')) = %(action)s
    """, values=values, as_dict=1)
    return nodes


# nextai.funnel.doctype.funnel_task.triggers.on_doctype_events.on_trigger_doc_events
def on_trigger_doc_events(doc, method):
    triggers = get_doc_event_trigger_nodes(doc.doctype, method)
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
