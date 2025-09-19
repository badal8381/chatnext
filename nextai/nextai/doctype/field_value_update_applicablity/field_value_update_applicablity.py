# Copyright (c) 2025, Hybrowlabs Technologies and contributors
# For license information, please see license.txt
# import frappe
import json

import frappe
from frappe.model.document import Document


class FieldValueUpdateApplicablity(Document):
    pass


def apply_field_updates():
    # fields to update
    field_value_update_applicablities = frappe.get_all(
        "Field Value Update Applicablity",
        fields=["name"],
        filters={
            "status": "Pending",
            "from_date_time": ("<=", frappe.utils.now()),
        },
    )
    for applicable_update in field_value_update_applicablities:
        fvua_doc = frappe.get_doc("Field Value Update Applicablity", applicable_update.name)
        try:
            fvua_doc.status = "Applied" if fvua_doc.to_date_time else "Completed"
            target_doc = frappe.get_doc(fvua_doc.target_doctype, fvua_doc.target_docname)
            fvua_doc.previous_value = json.dumps([target_doc.get(fvua_doc.target_field)], default=str)
            if fvua_doc.to_date_time:
                fvua_doc.reset_value = fvua_doc.previous_value
            target_doc.update(
                {
                    fvua_doc.target_field: json.loads(fvua_doc.applicable_value)[0]
                }
            )
            target_doc.save(ignore_permissions=True)
            fvua_doc.save(ignore_permissions=True)
        except Exception as e:
            fvua_doc.error = str(e)
            fvua_doc.status = "Applying Failed"
            fvua_doc.save(ignore_permissions=True)

    # fields to reset
    field_value_update_applicablities = frappe.get_all(
        "Field Value Update Applicablity",
        fields=["name"],
        filters=[
            ["status", "=", "Applied"],
            ["to_date_time", "<=", frappe.utils.now()],
            ["to_date_time", "is", "set"],
        ],
    )
    for applicable_update in field_value_update_applicablities:
        fvua_doc = frappe.get_doc("Field Value Update Applicablity", applicable_update.name)
        try:
            fvua_doc.status = "Completed"
            target_doc = frappe.get_doc(fvua_doc.target_doctype, fvua_doc.target_docname)
            fvua_doc.previous_value = json.dumps([target_doc.get(fvua_doc.target_field)], default=str)
            target_doc.update({fvua_doc.target_field: json.loads(fvua_doc.reset_value)[0]})
            target_doc.save(ignore_permissions=True)
            fvua_doc.save(ignore_permissions=True)
        except Exception as e:
            fvua_doc.error = str(e)
            fvua_doc.status = "Reset Failed"
            fvua_doc.save(ignore_permissions=True)
