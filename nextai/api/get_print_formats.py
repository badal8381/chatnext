import frappe


@frappe.whitelist()
# nextai.api.get_print_formats.get_print_formats
def get_print_formats(doctype):
    values = {
        'doctype': doctype,
    }
    formats = frappe.db.sql("""
        SELECT * 
        FROM `tabPrint Format` 
        WHERE `doc_type` = %(doctype)s
            and "disabled" = 0
    """, values=values, as_dict=1)
    return ['standard'] + [n.get('name') for n in formats]
