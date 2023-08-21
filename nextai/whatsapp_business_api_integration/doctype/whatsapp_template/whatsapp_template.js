// Copyright (c) 2023, Hybrowlabs Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('WhatsApp Template', {
  refresh: function (frm) {
    frm.add_custom_button("Refresh", function () {
      frappe.call({
        method: 'nextai.whatsapp_business_api_integration.doctype.whatsapp_template.whatsapp_template.fetchTemplate',
        args: {
          template_name: frm.doc.name
        },
        callback: function (res) {
          frappe.msgprint(res.message)
          frm.refresh()
        }
      });
    });
  }
});
