import frappe

from nextai.funnel.doctype.funnel_task.utils import get_fields, get_all_fields


# nextai.funnel.doctype.funnel_task.api.get_doc_fields
@frappe.whitelist()
def get_doc_fields(doctype):
    return get_all_fields(doctype)


# nextai.funnel.doctype.funnel_task.api.get_doc_whatsapp_fields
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


# nextai.funnel.doctype.funnel_task.api.get_doc_field_values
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


# nextai.funnel.doctype.funnel_task.api.get_trigger_field_list_with_contact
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
