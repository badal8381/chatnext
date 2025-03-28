import frappe


def execute():
    query = """
        UPDATE `tabDocField`
        SET options = %(options)s
        WHERE fieldtype = "Select"
        AND fieldname = "fieldtype"
        AND parent IN ("DocField", "Custom Field", "Customize Form Field")
    """

    options_text = """Autocomplete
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
Dynamic Form
Dynamic Link
Float
Fold
Form Builder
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

    frappe.db.sql(query, {"options": options_text})
    frappe.db.commit()
