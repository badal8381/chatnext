import frappe

@frappe.whitelist()
def get_print_formats(doctype):
    values = {
        'doc_type': doctype,
    }
    nodes = frappe.db.sql("""
    SELECT * 
        FROM `tabPrint Format` 
        WHERE `doc_type` = %(doc_type)s
            and disabled = "0"
    
    """, values=values, as_dict=1)
    return nodes
