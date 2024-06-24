import frappe


def execute():
    add_sync_contacts()


def add_sync_contacts():
    try:
        if frappe.db.exists(
            "Navbar Item",
            {
                "parent": "Navbar Settings",
                "item_label": "Sync Contacts",
                "action": 'console.log("hi")',
                "hidden": False,
            },
        ):
            return
        else:
            navbar_doc = frappe.get_doc("Navbar Settings", "Navbar Settings")
            navbar_doc.append(
                "settings_dropdown",
                {
                    "item_label": "Sync Contacts",
                    "action": "window.nativeInterface.SyncContacts()",
                    "item_type": "Action",
                    "hidden": False,
                },
            )
            navbar_doc.save(ignore_permissions=True)
    except Exception as e:
        frappe.logger("utils").exception(e)
        return
