import json

import frappe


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
            fields_list = json.loads(fields)
            fields = fields_list if isinstance(fields_list, list) else fields.split(',')
        except:
            fields = fields.split(',')
    return frappe.get_list(doctype, fields=fields, filters=filter_query, limit=int(float(limit)), order_by=sort)
