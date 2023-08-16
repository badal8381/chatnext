import frappe

@frappe.whitelist(allow_guest=True)
def is_chatnext_installed():
	return True
