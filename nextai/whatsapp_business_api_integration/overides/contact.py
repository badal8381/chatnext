import frappe
from frappe.contacts.doctype.contact.contact import Contact
from datetime import datetime, timedelta


class CustomContact(Contact):
    def mark_whatsapp_unregistered(self):
        #set as unregistered, this will be called from the send message api if the app fails to send message and error is because the contact is not registrered with whatsapp
        self.is_whatsapp_registered = False
        self.save(ignore_permissions=True)
        return
    
    def update_last_message_sent(self):
        self.last_whatsapp_message_sent = frappe.utils.now()
        self.save(ignore_permissions=True)
    
    @property
    def only_templated_whatsapp_message_allowed(self):
        # if the last message sent is after 24 hours should return true, else false.
        
        messages = frappe.get_all("WhatsApp Message", filters={}, order_by="creation desc", limit=1)

        if messages:
            last_message = frappe.get_doc("WhatsApp Message", messages[0].name)
            current_time = datetime.now()
            time_difference = current_time - last_message.creation

            if time_difference > timedelta(hours=24):
                return True
        return False

    
    # @property
    # def last_whatsapp_message_sent(self):
    #     # get the last message sent by the system to the contact, find its time and return it.
        
    #     messages = frappe.get_all("WhatsApp Message", filters={}, fields="*", order_by="creation desc", limit=1)
    #     if messages:
    #         last_message = frappe.get_doc("WhatsApp Message", messages[0].name)
    #         return last_message.creation
    #     else:
    #         return None
    
    
    def send_whatsapp_message(self, template, payload):
        return
    
    def send_email(self, email_template, payload):
        return
        