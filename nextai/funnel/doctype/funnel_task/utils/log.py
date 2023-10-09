import frappe


def log(*args):
    host_name = frappe.get_site_config().get('host_name')
    if host_name:
        return
    print(*args)
