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

    permission_roles = [{
        "role": contact.get("role"),
        "contact_linked_to_doctype": contact.get("contact_linked_to_doctype")
    } for contact in settings.contact_permission]

    if "System Manager" in user_roles:
        return "(`tabContact`.name REGEXP '' OR `tabContact`.name IS NULL)"

    # Create persona_type
    result_array = [item["contact_linked_to_doctype"]
                    for item in permission_roles if item["role"] in user_roles]
    persona_type = '|'.join(list(set(result_array)))

    if len(persona_type) == 0:
        # Just to return the ruturn nothing if user is not System Manager and has no permission
        return "(`tabContact`.persona_type REGEXP 'NOTHING FOUND')"

    return "(`tabContact`.persona_type REGEXP " + f"'{persona_type}')"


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
        return "(`tabWhatsApp Message`.name REGEXP '' OR `tabWhatsApp Message`.name IS NULL)"

    # Create persona_type
    result_array = [item["contact_linked_to_doctype"]
                    for item in permission_roles if item["role"] in user_roles]
    persona_type = '|'.join(list(set(result_array)))

    if len(persona_type) == 0:
        # Just to return the ruturn nothing if user is not System Manager and has no permission
        return "(`tabWhatsApp Message`.`to` REGEXP 'NOTHING FOUND')"

    return "(`tabWhatsApp Message`.`to` REGEXP (SELECT GROUP_CONCAT(`tabContact`.`name` SEPARATOR '|') FROM `tabContact` WHERE " + f"(`tabContact`.persona_type REGEXP '{persona_type}'))) OR (`tabWhatsApp Message`.`from` REGEXP (SELECT GROUP_CONCAT(`tabContact`.`name` SEPARATOR '|') FROM `tabContact` WHERE " + f"(`tabContact`.persona_type REGEXP '{persona_type}')))"
