import frappe


@frappe.whitelist()
def get_meta(doctype):
    return frappe.get_meta(doctype)


@frappe.whitelist()
def get_fields(doctype, docname=None, all_fields=False, detailed=False, include_breaks=True):
    return frappe.get_meta(doctype).fields
