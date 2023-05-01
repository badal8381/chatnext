import frappe


@frappe.whitelist()
def register(**kwargs):
    try:
        if not kwargs.get('token'): return "Please Specify Token"
        mp_doc = frappe.new_doc("Mobile Push Notification")
        mp_doc.token = kwargs.get('token')
        mp_doc.user_id = frappe.session.user
        mp_doc.save(ignore_permissions=True)
        return "User Id Token Registered"
    except Exception as e:
        return e
    
@frappe.whitelist()
def de_register(**kwargs):
    try:
        if not kwargs.get('token'): return "Please Specify Token"
        frappe.db.delete('Mobile Push Notification', {'token': kwargs.get('token'), 'user_id': frappe.session.user})
        return "User Id Token DE-Registered"
    except Exception as e:
        return e

