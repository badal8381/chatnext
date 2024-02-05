import frappe

API_URL = frappe.get_site_config().get('chatnext_core_origin') or 'https://chatnext.hybrowlabs.com'
EXPO_URL = 'https://exp.host/--/api/v2/push/send'
HOST_NAME = frappe.get_site_config().get('host_name')
