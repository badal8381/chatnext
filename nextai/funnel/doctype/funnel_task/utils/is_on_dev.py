import frappe


def is_on_dev():
    is_dev = frappe.get_site_config().get('is_on_dev')
    return True if is_dev else False
