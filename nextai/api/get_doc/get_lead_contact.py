import frappe

@frappe.whitelist()
def get_contact(lead_name):
    try:
        contacts = frappe.get_all(doctype="Contact", filters={'link_doctype': 'Lead', 'link_name': lead_name}, fields=["whatsapp_id", "name"])
        
        if len(contacts) > 0:
            contact = contacts[0]
            doc = frappe.get_doc("Contact", contact.name)

            primary_email = None
            for email in doc.get("email_ids"):
                if email.get("is_primary"):
                    primary_email = email.get("email_id")
                    break
            resp_data = {
                'whatsapp_id': doc.get("whatsapp_id"),
                'name': contact.name,
                'email_id': primary_email
                }
           
            return resp_data
    except Exception as e:
        print("Error:", e)
    return None


