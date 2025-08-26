import frappe

not_allowed_fields = [
    "Section Break",
    "Column Break",
    "Page Break",
    "Tab Break",
]


# nextai.api.get_doc_fields_list.get_doc_fields_list
@frappe.whitelist()
def get_doc_fields_list(doctype, include_breaks=False):
    meta_data = frappe.get_meta(doctype)
    fields = meta_data.get("fields")

    all_fields = []

    if fields:
        for field in fields:
            field_name = field.get("fieldname")
            field_type = field.get("fieldtype")
            label = field.get("label")

            if include_breaks or field_type not in not_allowed_fields:
                all_fields.append(
                    {"label": label, "value": field_name, "type": field_type}
                )

    return all_fields
