import frappe


def is_doctype_exists(doctype):
    try:
        frappe.get_doc(doctype)
        return True
    except frappe.DoesNotExistError:
        return False
