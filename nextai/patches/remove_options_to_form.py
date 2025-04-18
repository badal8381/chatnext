import frappe
from frappe import _

def execute():
    logger = frappe.logger("patches")

    try:
        # Check if "Form Builder" or "Dynamic Form" is already present in options
        rows = frappe.db.sql("""
            SELECT options
            FROM `tabDocField`
            WHERE fieldtype = 'Select'
            AND fieldname = 'fieldtype'
            AND parent IN ('DocField', 'Custom Field', 'Customize Form Field')
        """, as_dict=True)

        found = any(
            "Form Builder" in (row.options or "") or "Dynamic Form" in (row.options or "")
            for row in rows
        )

        if not found:
            logger.info("Patch skipped: 'Form Builder' or 'Dynamic Form' not found in existing options.")
            return

        new_options = """Autocomplete
Attach
Attach Image
Barcode
Button
Check
Code
Color
Column Break
Currency
Data
Date
Datetime
Duration
Dynamic Link
Float
Fold
Geolocation
Heading
HTML
HTML Editor
Icon
Image
Int
JSON
Link
Long Text
Markdown Editor
Password
Percent
Phone
Read Only
Rating
Section Break
Select
Signature
Small Text
Tab Break
Table
Table MultiSelect
Text
Text Editor
Time"""

        # Perform update
        frappe.db.sql("""
            UPDATE `tabDocField`
            SET options = %(options)s
            WHERE fieldtype = 'Select'
            AND fieldname = 'fieldtype'
            AND parent IN ('DocField', 'Custom Field', 'Customize Form Field')
        """, {"options": new_options})
        frappe.db.commit()

        logger.info("Patch applied successfully: 'fieldtype' options updated.")

    except Exception as e:
        frappe.db.rollback()  # Roll back in case of error
        logger.error(f"Error while applying patch to update fieldtype options: {frappe.get_traceback()}")
        # Optionally raise the error to stop the patch
        raise
