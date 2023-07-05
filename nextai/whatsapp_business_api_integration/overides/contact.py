import frappe
from frappe.contacts.doctype.contact.contact import Contact

class CustomContact(Contact):
    @property
    def only_templated_whatsapp_message_allowed(self):
        # if the last message sent is after 24 hours should return true, else false.
        return False
    
    @property
    def last_whatsapp_message_sent(self):
        # get the last message sent by the system to the contact, find its time and return it.
        return frappe.utils.now()