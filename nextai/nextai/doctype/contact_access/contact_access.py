# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class ContactAccess(Document):
    pass


def contact_query(user):
    if not user:
        user = frappe.session.user

    # get Whatsapp Settings
    settings = frappe.get_doc("Whatsapp Settings", "Whatsapp Settings")

    user_roles = [role_dict['role'] for role_dict in frappe.get_all(
        'Has Role', filters={'parent': user}, fields=['role'])]

    permission_roles = []

    for contact in settings.contact_permission:
        contact = {
            "role": contact.get("role"),
            "contact_linked_to_doctype": contact.get("contact_linked_to_doctype")
        }
        permission_roles.append(contact)

    if "System Manager" in user_roles:
        return "(`tabContact`.persona_type REGEXP '' OR `tabContact`.persona_type IS NULL)"

    # Create persona_type
    result_array = [item["contact_linked_to_doctype"]
                    for item in permission_roles if item["role"] in user_roles]
    persona_type = '|'.join(list(set(result_array)))

    return "(`tabContact`.persona_type REGEXP " + f"'{persona_type}')"
