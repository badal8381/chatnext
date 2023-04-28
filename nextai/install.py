import frappe


def after_install():
    try:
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