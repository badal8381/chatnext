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


def get_fields(doctype, value_prefix):
    fields = get_doc_fields(doctype)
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


# nextai.funnel.doctype.funnel_task.utils.get_doc_fields
@frappe.whitelist()
def get_doc_fields(doctype):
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


# nextai.funnel.doctype.funnel_task.utils.get_doc_whatsapp_fields
@frappe.whitelist()
def get_doc_whatsapp_fields(doctype):
    # TODO: send only probable whatsapp fields
    values = {
        'doctype': doctype
    }
    fields = frappe.db.sql("""
        select
            fieldname, fieldtype, label
        from `tabDocField`
        where
            parent= %(doctype)s
            and hidden=0
        """, values=values, as_dict=1)
    fields2 = frappe.db.sql("""
        select
            fieldname, fieldtype, label
        from `tabCustom Field`
        where
          dt=%(doctype)s
           and hidden=0
        """, values=values, as_dict=1)
    allFields = []
    for f in fields + fields2:
        fieldName = f.get("fieldname")
        fieldLabel = f.get("label")
        fieldType = f.get("fieldtype")
        if fieldName and fieldLabel:
            allFields.append({
                "fieldname": "trigger." + str(fieldName),
                "label": str(doctype) + "." + str(fieldLabel),
                "fieldtype": fieldType
            })
    allFields.append({
        "label": "Connected Contact",
        "value": "connected_contact",
        "type": "Contact"
    })
    return allFields


# nextai.funnel.doctype.funnel_task.utils.get_doc_field_values
@frappe.whitelist()
def get_doc_field_values(doctype, field_name, limit=100, skip=0):
    if not field_name:
        return []
    if not doctype:
        return []

    all_values = []
    values = {
        'doctype': f"tab%s" % doctype,
        'field_name': field_name,
        'limit': int(limit),
        'skip': int(skip)
    }
    sql = "select " + field_name + " from tab" + doctype + " limit %(limit)s offset %(skip)s"
    fetched_values = frappe.db.sql(sql, values=values, as_dict=1)

    # add unique values
    for value in fetched_values:
        field_value = value.get(field_name)
        if field_value not in all_values:
            all_values.append(field_value)

    return [{"value": value} for value in all_values]


# nextai.funnel.doctype.funnel_task.utils.get_trigger_field_list_with_contact
@frappe.whitelist()
def get_trigger_field_list_with_contact(trigger_doc, fieldType=None):
    trigger_fields = get_fields(trigger_doc, "trigger.")
    contactFields = get_fields("Contact", "contact.")
    allFields = [{
        "label": "Connected Contact",
        "value": "connected_contact",
        "type": "Contact"
    }]

    if not fieldType:
        allFields = trigger_fields + contactFields
    else:
        for trigger_field in trigger_fields:
            if trigger_field["type"] == fieldType:
                allFields.append(trigger_field)

    return allFields
