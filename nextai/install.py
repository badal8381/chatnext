def after_install():
    create_oauth_client()
    update_logout()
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


def update_logout():
    try:
        if frappe.db.exists("Navbar Item", {'parent': 'Navbar Settings', 'item_label': 'Log out',
                                            'action': 'window.nativeInterface.nextAilogout()'}):
            return
        else:
            navbar_doc = frappe.get_doc('Navbar Settings', 'Navbar Settings')
            navbar_doc.append('settings_dropdown', {
                'item_label': 'Log out',
                'action': 'window.nativeInterface.nextAilogout()',
                'item_type': 'Action',
                'hidden': False
            }
                              )
            navbar_doc.save(ignore_permissions=True)
            frappe.db.set_value('Navbar Item',
                                {'parent': 'Navbar Settings', 'item_label': 'Log out', 'action': 'frappe.app.logout()'},
                                'hidden', 1)
    except Exception as e:
        frappe.logger('utils').exception(e)
        return
