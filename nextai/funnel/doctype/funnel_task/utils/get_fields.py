import frappe


def get_all_fields(doctype):
    all_fields = [{
        "label": "Status",
        "value": 'status',
        "type": 'Select'
    }]
    metadata = frappe.get_meta(doctype)
    fields = metadata.fields
    for field in fields:
        fieldname, label, fieldtype = field.fieldname, field.label, field.fieldtype
        if not label:
            continue
        if not fieldname:
            continue
        if fieldname == 'status':
            continue
        all_fields.append({
            "label": str(label),
            "value": str(fieldname),
            "type": fieldtype
        })
    return all_fields


def get_fields(doctype, value_prefix):
    fields = get_all_fields(doctype)
    all_fields = []
    for field in fields:
        all_fields.append({
            "label": str(doctype) + "." + str(field.get("label")),
            "value": value_prefix + str(field.get("value")),
            "type": field.get("type")
        })
    return all_fields
