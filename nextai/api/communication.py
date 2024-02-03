import ast
import frappe
import json


@frappe.whitelist()
def get_communications(
    email_ids, limit_start=0, limit_page_length=25, order_by="creation DESC"
):
    or_filters = []
    email_ids = email_ids if isinstance(email_ids, list) else json.loads(email_ids)
    for email_id in email_ids:
        or_filters.append(["Communication", "sender", "=", email_id])
        or_filters.append(["Communication", "recipients", "=", email_id])

    communications = frappe.get_all(
        "Communication",
        fields="*",
        or_filters=or_filters,
        order_by=order_by,
        limit_start=limit_start,
        limit_page_length=limit_page_length,
    )

    for communication in communications:
        files = frappe.get_all(
            "File",
            fields="*",
            filters=[
                ["attached_to_doctype", "=", "Communication"],
                ["attached_to_name", "=", communication.name],
            ],
        )
        communication["attachments"] = files

    return communications
