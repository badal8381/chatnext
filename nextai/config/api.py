import frappe

API_URL = (
        frappe.get_site_config().get("chatnext_core_origin")
        or "https://chatnext.hybrowlabs.com"
)
EXPO_URL = "https://exp.host/--/api/v2/push/send"
HOST_NAME = (
        frappe.get_site_config().get("host_name")
        or frappe.get_site_config().get("localhost_name")
        or frappe.utils.get_url()
        or "http://127.0.0.1:8000"
)

WAHA_HOST = (
        frappe.get_site_config().get("waha_host")
        or "https://wahacn.hybrowlabs.com"
)

WAHA_API_KEY = (
        frappe.get_site_config().get("waha_api_key")
        or "XAw}az+AL@_7KH!p,wW&"
)
