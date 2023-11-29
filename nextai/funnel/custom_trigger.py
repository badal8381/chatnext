from nextai.funnel.doctype.funnel_task.triggers.on_doctype_events import get_custom_event_trigger_nodes
from nextai.funnel.doctype.funnel_task.utils.create_tasks_from_triggers import create_tasks_from_triggers


def trigger_event(doc, event_name):
    triggers = get_custom_event_trigger_nodes(doc.doctype, event_name)
    data = {
        "doc": doc.as_dict(),
        "event": event_name
    }
    create_tasks_from_triggers(triggers, data)

# @frappe.whitelist(allow_guest=True)
# def test_event_trigger():
#     trigger_event(frappe.get_doc("Contact", "Ayan"), "dev_test_event")
