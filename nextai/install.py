import frappe
from nextai.config.api import HOST_NAME


def after_install():
    try:
        oauth_doc = frappe.new_doc('OAuth')
        oauth_doc.app_name = 'ChatNext'
        oauth_doc.default_redirect_uri = f"{HOST_NAME}/oauth/callback"
        oauth_doc.scopes = 'all openid'
        oauth_doc.save(ignore_permissions=True)
    except Exception as e:
        return 