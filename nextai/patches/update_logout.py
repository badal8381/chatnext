import frappe

def execute():
    update_logout()
    return

def update_logout():
    try:
        if frappe.db.exists("Navbar Item", {'parent': 'Navbar Settings', 'item_label':'Log out', 'action': 'window.nativeInterface.nextAilogout()'}):
            return
        else:
            navbar_doc = frappe.get_doc('Navbar Settings', 'Navbar Settings')
            navbar_doc.append('settings_dropdown',{
                    'item_label':'Log out', 
                    'action':'window.nativeInterface.nextAilogout()',
                    'item_type': 'Action',
                    'hidden': False
                }
            )
            navbar_doc.save(ignore_permissions=True)
            frappe.db.set_value('Navbar Item', {'parent': 'Navbar Settings','item_label':'Log out', 'action':'frappe.app.logout()'}, 'hidden', 1)
    except Exception as e:
        frappe.logger('utils').exception(e)
        return 