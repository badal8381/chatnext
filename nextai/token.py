import frappe
from nextai.utils import create_response

@frappe.whitelist()
def register(**kwargs):
    try:
        if not kwargs.get('token'): return create_response("Error", "Please Specify Token")
        mp_doc = frappe.new_doc("Mobile Push Notification")
        mp_doc.token = kwargs.get('token')
        mp_doc.user_id = frappe.session.user
        mp_doc.save(ignore_permissions=True)
        return create_response("Success", "User Id Token Registered")
    except Exception as e:
        return create_response("Error", e)
    
@frappe.whitelist()
def de_register(**kwargs):
    try:
        if not kwargs.get('token'): return create_response("Error", "Please Specify Token")
        if not frappe.db.exists('Mobile Push Notification', {'token': kwargs.get('token'), 'user_id': frappe.session.user}):
            return create_response("Error", f"Mobile Push Notification Token Not Present For User {frappe.session.user}, Token {kwargs.get('token')}")
        frappe.db.delete('Mobile Push Notification', {'token': kwargs.get('token'), 'user_id': frappe.session.user})
        return create_response("Success", "User Id Token DE-Registered")
    except Exception as e:
        return create_response("Error", e)

