from nextai.funnel.doctype.funnel_task.funnel_task import queue_execute_pending_tasks
from nextai.funnel.doctype.funnel_task.triggers.on_doctype_events import get_custom_event_trigger_nodes
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import get_action_nodes_from_trigger


def trigger_event(doc, event_name):
    triggers = get_custom_event_trigger_nodes(doc.doctype, event_name)
    data = {
        "doc": doc.as_dict(),
        "event": event_name
    }
    if len(triggers):
        for trigger in triggers:
            actions = get_action_nodes_from_trigger(trigger.id)
            for action_node in actions:
                create_new_task(data, action_node.id, trigger.id, "")
        queue_execute_pending_tasks()

# @frappe.whitelist(allow_guest=True)
# def test_event_trigger():
#     trigger_event(frappe.get_doc("Contact", "Ayan"), "dev_test_event")
