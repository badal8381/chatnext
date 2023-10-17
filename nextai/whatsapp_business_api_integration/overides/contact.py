from datetime import datetime, timedelta

import frappe
from frappe.contacts.doctype.contact.contact import Contact



class CustomContact(Contact):
    def mark_whatsapp_unregistered(self):
        # set as unregistered, this will be called from the send message api if the app fails to send message and error is because the contact is not registrered with whatsapp
        self.is_whatsapp_registered = False
        self.save(ignore_permissions=True)
        return

    def update_last_message_sent(self):
        self.last_whatsapp_message_sent = frappe.utils.now()
        self.save(ignore_permissions=True)

    @property
    def test_field(self):
        return 1

    def update_template_allowed(self):
        # if the last message sent is after 24 hours should return true, else false
        if self.last_whatsapp_message_sent:
            last_message_creation = self.last_whatsapp_message_sent

            if type(self.last_whatsapp_message_sent) == str:
                try:
                    last_message_creation = datetime.strptime(self.last_whatsapp_message_sent, '%Y-%m-%d %H:%M:%S')
                except:
                    last_message_creation = datetime.strptime(self.last_whatsapp_message_sent, '%Y-%m-%d %H:%M:%S.%f')

            current_time = datetime.now()
            time_difference = current_time - last_message_creation
           
            if time_difference < timedelta(hours=24):
                self.db_set('only_templated_whatsapp_message_allowed', False)
            else:
                self.db_set('only_templated_whatsapp_message_allowed', True)

    def before_insert(self):

        if self.whatsapp_id:
            new_phone_object = {
                'name': frappe.generate_hash('Contact Phone'),
                'owner': self.owner,
                'creation': frappe.utils.now(),
                'modified': frappe.utils.now(),
                'modified_by': self.modified_by,
                'docstatus': 0,
                'idx': 1,
                'phone': "+" + self.whatsapp_id,
                'is_primary_phone': 1,
                'is_primary_mobile_no': 1,
                'parent': self.name,
                'parentfield': 'phone_nos',
                'parenttype': 'Contact',
                'doctype': 'Contact Phone'
            }

            self.append('phone_nos', new_phone_object)     
                
    def after_insert(self):
        self.update_personal_type()
        self.update_is_whatsapp_registered()
        self.update_template_allowed()

    def on_update(self):
        self.update_personal_type()
        self.update_is_whatsapp_registered()
        self.update_template_allowed()

    def update_is_whatsapp_registered(self):
        if self.whatsapp_id:
            if self.is_whatsapp_registered:
                return
            self.is_whatsapp_registered = True
            self.save()
            return
        if not self.is_whatsapp_registered:
            return

        self.is_whatsapp_registered = False
        self.save()
        return

    def update_personal_type(self):
        links = []
        for link in self.links:
            links.append(link.link_doctype)

        persona_type = ", ".join(links)
        if persona_type == self.persona_type:
            return
        self.db_set('persona_type', persona_type)

    def send_whatsapp_message(self, template, payload):
        return

    def send_email(self, email_template, payload):
        return
 