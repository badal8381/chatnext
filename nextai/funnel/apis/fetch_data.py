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
    if doctype == 'Doctype':
        return frappe.get_all('Doctype', fields=fields, filters=filter_query, limit=limit, order_by=sort)
    return frappe.get_list(doctype, fields=fields, filters=filter_query, limit=limit, order_by=sort)
