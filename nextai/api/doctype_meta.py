import frappe

minimal_fields_keys = ['fieldname', 'fieldtype', 'label', 'description', 'options', 'reqd', 'is_virtual', 'hidden', 'in_list_view', 'read_only', 'set_only_once']


def pick_fields(obj: dict, fields: list[str]):
    return {f: obj[f] for f in fields if f in obj}


@frappe.whitelist()
def get_meta(doctype):
    return frappe.get_meta(doctype)


@frappe.whitelist()
def get_fields(
    doctype, docname=None,
    field_name_only: int | bool = False,
    include_breaks: int | bool = True,
    all_fields: int | bool = False,
    detailed: int | bool = False,
    field_keys=None,
):
    if field_keys is None:
        field_keys = minimal_fields_keys
    if docname and not frappe.db.exists(doctype, docname):
        return None
    meta = frappe.get_doc(doctype, docname).meta if docname else frappe.get_meta(doctype)
    fields = meta.fields
    table_fields = [f for f in fields if f.fieldtype.startswith("Table")]
    table_fields = [f for f in table_fields if f.permlevel != 1000]
    for f in table_fields:
        if f.permlevel == 1001:
            f.read_only = True
    if not all_fields:
        permitted_fields = meta.get_permitted_fieldnames()
        fields = [f for f in fields if f.fieldname in permitted_fields or f.fieldtype.endswith("Break")]
    if not include_breaks:
        fields = [f for f in fields if not f.fieldtype.endswith("Break")]
    if field_name_only:
        fields = [f.fieldname for f in fields]
    else:
        if "read_only" in field_keys:
            writable_fields = meta.get_permitted_fieldnames(permission_type='write')
            for f in fields:
                if f.fieldname in writable_fields:
                    f.read_only = False
                else:
                    f.read_only = True
        if not detailed:
            fields = [pick_fields(f.as_dict(), field_keys) for f in fields]
    return fields + table_fields
