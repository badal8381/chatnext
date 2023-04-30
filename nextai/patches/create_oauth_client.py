import frappe

def execute():
    create_oauth_client()
    return


import frappe
def create_oauth_client():
    try:
        if frappe.db.exists('OAuth Client', {'app_name': 'ChatNext'}): return
        host_name = frappe.get_site_config().get('host_name')
        oauth_doc = frappe.new_doc('OAuth Client')
        oauth_doc.app_name = 'ChatNext'
        if not host_name:
            host_name = "http://localhost:8000"
        oauth_doc.default_redirect_uri = f"{host_name}/oauth/callback"
        oauth_doc.scopes = 'all openid'
        oauth_doc.save(ignore_permissions=True)
    except Exception as e:
        return 