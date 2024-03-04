frappe.ui.form.on('Lead', {
  // on refresh event
  refresh(frm) {
    // if reference_type and reference_name are set,
    // add a custom button to go to the reference form
    frappe.call({
      method: 'nextai.api.get_doc.get_lead_contact.get_contact',
      args: {
        lead_name: frm.doc.name,
      },
      callback: function (response) {
        if (response.message) {
          const contact = response.message

          const whatsappChat = document.getElementById('whatsapp_mail_chat')
          const el = document.createElement('whatsapp-chat')
          el.userName = contact?.name; 
          el.userContact = contact?.whatsapp_id; 
          el.userEmail = contact?.email_id; 
          if (whatsappChat) {
            whatsappChat.appendChild(el)
          }
        }
      },
    })
  },
})