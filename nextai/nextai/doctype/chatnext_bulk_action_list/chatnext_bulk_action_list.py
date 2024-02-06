# Copyright (c) 2024, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class ChatNextBulkActionList(Document):
    pass


@frappe.whitelist()
def get_bulk_action_item_list(name, offset=0, limit=20, order_by="creation"):
    values = {
        "order_by": order_by,
        "name": name,
        "limit": int(limit),
        "offset": int(offset)
    }

    result_list = frappe.db.sql("""
            SELECT *
            FROM `tabCN BA List Item`
            WHERE `parent` = %(name)s
            ORDER BY `{}` DESC
            LIMIT %(limit)s OFFSET %(offset)s
        """.format(
        order_by
    ), values=values, as_dict=1)

    documents = []

    for item in result_list:
        doctype = item.get("doc_type")
        docname = item.get("docname")

        if doctype and docname:
            doc = frappe.get_doc(doctype, docname)

            documents.append(
                {
                    **item,
                    "doc": doc.as_dict()
                }
            )

    ba_list_doc = frappe.db.sql("""
        SELECT *
        FROM `tabChatNext Bulk Action List`
        WHERE name = %(name)s
    """, values, as_dict=True, )

    return {
        **ba_list_doc[0],
        "documents": documents,
    }
