import frappe
from frappe.utils.safe_exec import safe_exec


@frappe.whitelist()
def get_searched_doc_list(doctype: str, q: str = '', limit=20, fields=None, sort='name'):
    if fields is None:
        fields = ['name']
    if q:
        filter_query = [
            ["name", "like", f"%{q}%"]
        ]
    else:
        filter_query = []

    if isinstance(fields, str):
        try:
            locals_vars = {}
            safe_exec("fields =" + fields, _locals=locals_vars)
            parsed_fields = locals_vars.get("fields")
            fields = parsed_fields if isinstance(parsed_fields, list) else fields.split(',')
        except:
            fields = fields.split(',')
    return frappe.get_list(doctype, fields=fields, filters=filter_query, limit=int(float(limit)), order_by=sort)
