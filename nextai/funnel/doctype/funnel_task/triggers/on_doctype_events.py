import json
import traceback

import frappe
from nextai.funnel.doctype.funnel_task.utils.create_tasks_from_triggers import create_tasks_from_triggers
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import get_action_nodes_from_trigger_with_source_handle_id
from nextai.funnel.doctype.funnel_task.utils.logger import error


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


# for async call
def create_after_email_insert_tasks(workflows_ids, triggers_ids, doc_name, doc_type):
    try:
        # handle email insert - find if doc is associated with communication doc
        communication_docs = frappe.get_all('Communication', filters={
            "reference_doctype": doc_type,
            "reference_name": doc_name,
        }, fields=['*'])
        if communication_docs:
            communication_doc = communication_docs[0]
            attachments = frappe.get_all('File', filters={
                'attached_to_doctype': 'Communication',
                'attached_to_name': communication_doc.name
            }, fields=['name', 'file_url'])
            data = {
                'communication': communication_doc,
                'attachments': attachments,
            }
            for i in range(len(triggers_ids)):
                triggers_id = triggers_ids[i]
                workflows_id = workflows_ids[i]
                workflow = frappe.get_doc("Funnel Workflow", workflows_id)

                actions = get_action_nodes_from_trigger_with_source_handle_id(triggers_id, 'on_email_insert')
                if actions:
                    variables = json.loads(workflow.variables)
                    workflow.update({
                        "variables": json.dumps({
                            **variables,
                            **data
                        }, default=str)
                    })
                    workflow.save(ignore_permissions=True)
                    
                for action_node in actions:
                    create_new_task(workflows_id, action_node.id, triggers_id, "")
    except Exception as e:
        error(str(e))
        error(traceback.format_exc().split('\n'))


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
            if updated_field and (event == "on_update" or event == "on_update_after_submit"):
                doc_before_update = doc.get_doc_before_save()
                if not doc_before_update:
                    continue
                if doc.get(updated_field) != doc_before_update.get(updated_field):
                    valid_triggers.append(trigger)
            else:
                valid_triggers.append(trigger)
        created_workflow_ids = create_tasks_from_triggers(valid_triggers, data)
        payload = {
            'doc_name': doc.name,
            'doc_type': doc.doctype,
            'workflows_ids': created_workflow_ids,
            'triggers_ids': [t.id for t in valid_triggers],
        }
        if event == "after_insert":
            frappe.enqueue(
                'nextai.funnel.doctype.funnel_task.triggers.on_doctype_events.create_after_email_insert_tasks',
                queue="long",
                is_async=True,
                **payload
            )
            # create_after_email_insert_tasks(**payload)
    except Exception as e:
        error(str(e))


@frappe.whitelist()
def t10():
    on_trigger_doc_events(frappe.get_doc('Lead', 'CRM-LEAD-2025-01081'), 'after_insert')
