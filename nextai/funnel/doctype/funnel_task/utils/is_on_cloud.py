import frappe


def is_on_cloud():
    # return True
    host_name = frappe.get_site_config().get('host_name')
    return True if host_name else False
