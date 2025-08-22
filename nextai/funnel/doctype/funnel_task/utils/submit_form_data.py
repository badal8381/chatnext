import frappe
import json
from frappe.utils import now

def log_form_submission(reference_doctype, reference_docname, reference_form, form_data, submitted_by=None):
    try:
        if not all([reference_doctype, reference_docname, reference_form, form_data]):
            raise ValueError("Missing required values: reference_doctype, reference_docname, reference_form, or form_data")

        submitted_by = submitted_by or frappe.session.user
        # Ensure form_data is stored as a JSON string
        form_data_json = json.dumps(form_data, indent=2) if isinstance(form_data, dict) else str(form_data)
        get_doc=frappe.get_doc(reference_doctype, reference_docname)
        doc = frappe.get_doc({
            "doctype": "Submitted Forms",
            "reference_doctype": get_doc.doc_type,
            "reference_docname": get_doc.doc_name,
            "reference_form": reference_form,
            "submitted_by": submitted_by,
            "submitted_at": now(),
            "form_data_json": form_data_json
        })

        doc.insert(ignore_permissions=True)

    except Exception as e:
        frappe.log_error(
            title="Error in log_form_submission",
            message=f"{str(e)}\n\n{frappe.get_traceback()}"
        )
