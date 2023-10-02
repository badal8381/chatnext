# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class FunnelNode(Document):
    pass


# nextai.funnel.doctype.funnel_node.funnel_node.get_email_fields
@frappe.whitelist()
def get_email_fields(doctype):
    values = {
        'doctype': doctype
    }
    fields = frappe.db.sql("""
            select
            	fieldname, fieldtype, label
            from `tabDocField`
            where
            	parent= %(doctype)s
             	and
              	((fieldtype='Link' and options='User') or (fieldtype='Link' and options='email') or (fieldtype='Link' and options='Contact') or (fieldtype='Link' and options='Phone'));
    """, values=values, as_dict=1)
    return fields

# option = phone
