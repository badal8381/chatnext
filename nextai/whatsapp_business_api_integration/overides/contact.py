from frappe.contacts.doctype.contact.contact import Contact


class CustomContact(Contact):
    def mark_whatsapp_unregistered(self):
        # set as unregistered, this will be called from the send message api if the app fails to send message and error is because the contact is not registrered with whatsapp
        self.is_whatsapp_registered = False
        self.save(ignore_permissions=True)
        return

    def after_insert(self):
        self.update_personal_type()
        self.update_is_whatsapp_registered()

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
