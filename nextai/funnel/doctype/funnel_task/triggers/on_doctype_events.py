import frappe

from nextai.funnel.doctype.funnel_task.utils.create_tasks_from_triggers import create_tasks_from_triggers
from nextai.funnel.doctype.funnel_task.utils.logger import debug


def get_doc_event_trigger_nodes(doctype, action):
    values = {
        'doctype': doctype,
        'action': action
    }
    nodes = frappe.db.sql("""
        SELECT *
        FROM `tabFunnel Definition`
        WHERE `element_type` = 'Trigger'
        and parenttype = 'Funnel Published' 
        and parent in (
            select name 
            from `tabFunnel Published`
            where published = 1
        )
        and type = 'document_event_trigger'
        and  JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.doctype')) = %(doctype)s
        and  JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.action')) = %(action)s
    """, values=values, as_dict=1)
    return nodes


def get_custom_event_trigger_nodes(doctype, event_name):
    values = {
        'doctype': doctype,
        'event_name': event_name
    }
    nodes = frappe.db.sql("""
        select *
        from `tabFunnel Definition`
        where  type in (
            select name
            from `tabFunnel Node`
            where is_custom = 1
            and parenttype = 'Funnel Published'
            and parent in (
                select name from `tabFunnel Published`
                where published = 1
            )
            and element_type = 'Trigger'
            and trigger_event_name = %(event_name)s
        )
        and  JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.doctype')) = %(doctype)s
    """, values=values, as_dict=1)
    return nodes


# nextai.funnel.doctype.funnel_task.triggers.on_doctype_events.on_trigger_doc_events
def on_trigger_doc_events(doc, event):
    try:
        # set_funnel_user()
        triggers = get_doc_event_trigger_nodes(doc.doctype, event)
        data = {
            "doc": doc.as_dict(),
            "event": event
        }
        valid_triggers = []
        for trigger in triggers:
            node_data = frappe.parse_json(trigger.data)
            updated_field = node_data.get("updated_field")
            if event == "on_update":
                doc_before_update = doc.get_doc_before_save()
                if not updated_field:
                    continue
                if not doc_before_update:
                    continue
                if doc.get(updated_field) != doc_before_update.get(updated_field):
                    valid_triggers.append(trigger)
            else:
                valid_triggers.append(trigger)
        create_tasks_from_triggers(valid_triggers, data)
    except Exception as e:
        debug(str(e))
