import frappe
from frappe.oauth import get_url_delimiter


@frappe.whitelist()
def get_doc_meta(doc_name):
    return frappe.get_meta(doc_name)


@frappe.whitelist()
def get_session():
    if frappe.session.user:
        otoken = frappe.new_doc("OAuth Bearer Token")
        otoken.client = request.client["name"]
        try:
            otoken.user = (
                request.user
                if request.user
                else frappe.db.get_value(
                    "OAuth Bearer Token",
                    {"refresh_token": request.body.get("refresh_token")},
                    "user",
                )
            )
        except Exception:
            otoken.user = frappe.session.user
        otoken.scopes = get_url_delimiter().join(request.scopes)
        otoken.access_token = token["access_token"]
        otoken.refresh_token = token.get("refresh_token")
        otoken.expires_in = token["expires_in"]
        otoken.save(ignore_permissions=True)
        frappe.db.commit()
    return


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
