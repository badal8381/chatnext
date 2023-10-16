import frappe


@frappe.whitelist()
def link_doctype_with_contact(doc_type, doc_name, contact):
    # print("link_doctype_with_contact", doc_type, doc_name, contact)
    contact = frappe.get_doc("Contact", contact)
    contact.append("links", {"link_doctype": doc_type, "link_name": doc_name})
    contact.save()
    return True
