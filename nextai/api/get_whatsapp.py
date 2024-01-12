import frappe

@frappe.whitelist()
def get_whatsapp(docname,doctype="Lead"):
    values = {
        'doctype': doctype,
        'docname': docname
    }
    contacts = frappe.db.sql("""
       select whatsapp_id
        from tabContact
        where name in (select parent
                       from `tabDynamic Link`
                       where link_doctype = %(doctype)s
                         and link_name = %(docname)s
                         and parenttype = 'Contact')
          and whatsapp_id is not null
        order by tabContact.creation desc
        limit 1
    """, values=values, as_dict=1)
    if not len(contacts): return None 
    return contacts[0].get('whatsapp_id')
