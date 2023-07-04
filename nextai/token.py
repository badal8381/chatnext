import frappe
from nextai.utils import create_response
import json


@frappe.whitelist()
def register(**kwargs):
    try:
        if not kwargs.get("token"):
            return create_response("Error", "Please Specify Token")
        if frappe.db.exists(
            "Mobile Push Token",
            {"user_id": frappe.session.user, "token": kwargs.get("token")},
        ):
            return ("Success", "User Id Already Registered")
        mp_doc = frappe.new_doc("Mobile Push Token")
        mp_doc.token = kwargs.get("token")
        mp_doc.user_id = frappe.session.user
        mp_doc.save(ignore_permissions=True)
        return create_response("Success", "User Id Token Registered")
    except Exception as e:
        return create_response("Error", e)


@frappe.whitelist()
def de_register(token):
    try:
        token = json.loads(token)
        if not token.get("data"):
            return "Please Specify EXPO Token"
        token = token.get("data")
        if not frappe.db.exists("Mobile Push Token", {"token": token}):
            return f"Mobile Push Token {token.get('data')} Not Present !"
        frappe.db.delete("Mobile Push Token", {"token": token})
        return True
    except Exception as e:
        return e
