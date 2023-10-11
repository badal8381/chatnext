import frappe


def get_associated_contacts(doctype, doc_name):
    values = {
        'doctype': doctype,
        'doc_name': doc_name
    }

    contacts = frappe.db.sql("""
        select *
        from
        `tabDynamic Link` where
        link_doctype = %(doctype)s and parenttype = 'Contact' and link_name = %(doc_name)s
    """, values=values, as_dict=1)
    return [contact.parent for contact in contacts]
