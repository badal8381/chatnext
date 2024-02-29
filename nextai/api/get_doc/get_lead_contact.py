
import frappe

@frappe.whitelist()
def get_contact(lead_name):
    try:
        contacts = frappe.get_all(doctype="Contact",filters={'link_doctype':'Lead','link_name':lead_name},fields=["whatsapp_id","name"])
        if len(contacts):return contacts[0]
    except:
        pass
    return None