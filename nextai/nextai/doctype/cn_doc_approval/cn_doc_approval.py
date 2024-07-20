# Copyright (c) 2024, Hybrowlabs Technologies and contributors
# For license information, please see license.txt
import frappe
from frappe.client import get_list
from frappe.model.document import Document


class CNDocApproval(Document):
    pass


# nextai.nextai.doctype.cn_doc_approval.cn_doc_approval.get_doctype_list
@frappe.whitelist()
def get_doctype_list():
    real_user = frappe.session.user
    frappe.session.user = "Administrator"
    doctype_list = get_list("DocType", filters={"istable": 0}, limit_page_length=0)
    frappe.session.user = real_user
    return [d.name for d in doctype_list]
