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
        values = {
            'q': f'%{q}%'
        }
        limit = int(limit)
        return frappe.db.sql(f"""
            SELECT name
            FROM `tabDoctype`
            WHERE `name` like %(q)s
            order by name
            limit {limit}
        """, values=values, as_dict=1)
    return frappe.get_list(doctype, fields=fields, filters=filter_query, limit=limit, order_by=sort)
