import frappe

@frappe.whitelist()
def is_chatnext_installed():
	return True
