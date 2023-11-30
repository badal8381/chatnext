from frappe.contacts.doctype.contact.contact import Contact
import frappe


class CustomContact(Contact):
    def mark_whatsapp_unregistered(self):
        # set as unregistered, this will be called from the send message api if the app fails to send message and error is because the contact is not registrered with whatsapp
        self.is_whatsapp_registered = False
        self.save(ignore_permissions=True)
        return
     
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
        else:
            try:
               if self.phone_nos and len(self.phone_nos) > 0:
                 primary_phone_object = next((phone_obj for phone_obj in self.phone_nos if phone_obj.get('is_primary_phone') == 1), None)
        
                 if primary_phone_object:
                  phone_number = primary_phone_object.get('phone')
                  phone = str(phone_number).lstrip('+')
            
                  if len(phone) == 10:
                    phone = '91' + phone 
                  self.whatsapp_id = phone 

            except: pass


    def after_insert(self):
        self.update_personal_type()
        self.update_is_whatsapp_registered()
        self.update_whatsapp_id()


    def update_whatsapp_id(self):
        try:
            phone = str(self.phone).lstrip('+')
            if not self.whatsapp_id and phone and len(phone) >= 10:
                if len(phone) == 10:
                    phone = '91' + phone 
                self.whatsapp_id = phone 
                self.save()
        except: pass           

    def on_update(self):
        self.update_personal_type()
        self.update_is_whatsapp_registered()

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
            if link.link_doctype not in links:
                links.append(link.link_doctype)

        persona_type = ", ".join(links)
        if persona_type == self.persona_type:
            return
        self.db_set('persona_type', persona_type)

    def send_whatsapp_message(self, template, payload):
        return

    def send_email(self, email_template, payload):
        return
 