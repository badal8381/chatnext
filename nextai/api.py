import frappe


@frappe.whitelist()
def get_doc_meta(doc_name):
    return frappe.get_meta(doc_name)