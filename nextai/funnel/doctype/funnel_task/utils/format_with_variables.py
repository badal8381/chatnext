import frappe


def format_with_variables(text, variables):
    if not text:
        return ""
    if not variables:
        return text
    return frappe.render_template(text, variables)
