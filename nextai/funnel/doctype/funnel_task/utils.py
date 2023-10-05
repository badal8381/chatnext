import frappe
from erpnext.crm.utils import get_open_activities


def get_associated_contacts(doctype, doc_name):
    values = {
        'doctype': doctype,
        'doc_name': doc_name
    }

    contacts = frappe.db.sql("""
        select *
        from
        `tabDynamic Link` where
        link_doctype = %(doctype)s and parenttype = 'Contact' and link_name = %(doc_name)s
    """, values=values, as_dict=1)
    return [contact.parent for contact in contacts]


def get_all_fields(doctype):
    allFields = []
    metadata = frappe.get_meta(doctype)
    fields = metadata.fields
    for field in fields:
        fieldname, label, fieldtype = field.fieldname, field.label, field.fieldtype
        if not label:
            continue
        if not fieldname:
            continue
        allFields.append({
            "label": str(label),
            "value": str(fieldname),
            "type": fieldtype
        })
    return allFields


def get_fields(doctype, value_prefix):
    fields = get_all_fields(doctype)
    allFields = []
    for field in fields:
        allFields.append({
            "label": str(doctype) + "." + str(field.get("label")),
            "value": value_prefix + str(field.get("value")),
            "type": field.get("type")
        })
    return allFields


def get_assigned_users(doctype, doc_name):
    assignments = get_open_activities(doctype, doc_name)
    return assignments.get("tasks") or []


def get_actions_from_trigger(trigger_id):
    values = {
        'trigger_id': trigger_id,
    }
    # todo: update for multiple triggers targeting one action
    nodes = frappe.db.sql("""
    select * from `tabFunnel Definition` where element_type = 'Action' and id in (
        select target
        from `tabFunnel Definition`
        WHERE `element_type` = 'edge'
        and source = %(trigger_id)s
    );
    """, values=values, as_dict=1)
    return nodes


def get_action_node_from_id(node_id):
    values = {
        'id': node_id
    }
    node = frappe.db.sql("""
        SELECT
            *
        FROM
            `tabFunnel Definition`
        WHERE element_type = 'Action'
        and id = %(id)s
    """, values=values, as_dict=1)
    return node

@frappe.whitelist()
def get_custom_trigger_funnels(doctype):
    values = {
        'doctype': doctype,
    }
    nodes = frappe.db.sql("""
    SELECT * 
        FROM `tabFunnel Definition`
        WHERE `element_type` = 'Trigger'
        and type = 'Custom Trigger'
        and  JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.doctype')) = %(doctype)s
    """, values=values, as_dict=1)
    return nodes