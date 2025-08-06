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

    if not settings.contact_permission:
        return

    permission_roles = [{
        "role": contact.get("role"),
        "contact_linked_to_doctype": contact.get("contact_linked_to_doctype")
    } for contact in settings.contact_permission]

    if "System Manager" in user_roles:
        return

    # Create persona_type
    result_array = [item["contact_linked_to_doctype"]
                    for item in permission_roles if item["role"] in user_roles]
    persona_type = '|'.join(list(set(result_array)))

    if len(persona_type) == 0:
        # Just to ruturn nothing if user is not System Manager and has no permission
        return "0"

    return f"(`tabContact`.persona_type REGEXP '{persona_type}')"


def whatsapp_message_query(user):
    if not user:
        user = frappe.session.user

    # get Whatsapp Settings
    settings = frappe.get_doc("Whatsapp Settings", "Whatsapp Settings")

    user_roles = [role_dict['role'] for role_dict in frappe.get_all(
        'Has Role', filters={'parent': user}, fields=['role'])]

    permission_roles = [{
        "role": contact.get("role"),
        "contact_linked_to_doctype": contact.get("contact_linked_to_doctype")
    } for contact in settings.contact_permission]

    if "System Manager" in user_roles:
        return

    # Create persona_type
    result_array = [item["contact_linked_to_doctype"]
                    for item in permission_roles if item["role"] in user_roles]
    persona_type = '|'.join(list(set(result_array)))

    if len(persona_type) == 0:
        # Just to ruturn nothing if user is not System Manager and has no permission
        return "0"

    return f"""
        (
            `tabWhatsApp Message`.`to` IN 
            (
                SELECT `name` FROM `tabContact` WHERE `tabContact`.persona_type REGEXP '{persona_type}'
            )
            OR `tabWhatsApp Message`.`from` IN 
            (
                SELECT `name` FROM `tabContact` WHERE `tabContact`.persona_type REGEXP '{persona_type}' 
            )
        )
    """
