import frappe

@frappe.whitelist(allow_guest=True)
def get_csrf_token():
    csrf_token=frappe.sessions.get_csrf_token()
    frappe.db.commit()
    return csrf_token
