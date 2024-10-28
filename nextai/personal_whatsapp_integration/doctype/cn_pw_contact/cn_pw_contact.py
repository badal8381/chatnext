# Copyright (c) 2024, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

from nextai.api.webhook.personal_whatsapp import save_contact_by_session
from nextai.personal_whatsapp_integration.doctype.utils import waha_api_dispatcher


class CNPWContact(Document):
    pass


@frappe.whitelist()
def create_whatsapp_contact(user_id: str, session: str):
    if not frappe.db.exists("CN PW Contact", {"user_id": user_id}):
        save_contact_by_session(user_id, session)
        return 1
    return "Contact Already Exists"


@frappe.whitelist()
def get_whatsapp_contact(user_id: str, session: str):
    url = f"/api/contacts/check-exists?phone={user_id}&session={session}"
    response = waha_api_dispatcher("GET", url)
    contact_data = response.json()
    if contact_data["numberExists"]:
        userId = contact_data["chatId"]
        url = f"/api/contacts?contactId={userId}&session={session}"
        response = waha_api_dispatcher("GET", url)
        user_data = response.json()
        return user_data
    else:
        return contact_data
