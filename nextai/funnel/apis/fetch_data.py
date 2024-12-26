from soupsieve.util import lower

import frappe


def get_searched_doc_list(doctype: str, q: str = '', limit=20, fields=None):
    if fields is None:
        fields = ['*']
    if q:
        filter_query = [
            ["LOWER(name)", "like", f"%{lower(q)}%"]
        ]
    else:
        filter_query = []
    return frappe.get_list(doctype, fields=fields, filter=filter_query, limit=limit)
