// Copyright (c) 2023, Hybrowlabs Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('WhatsApp Template', {
  refresh: function (frm) {
    frm.page.add_menu_item(__("Fetch templates from meta"), function () {
      frappe.call({
        method: 'nextai.whatsapp_business_api_integration.doctype.whatsapp_template.whatsapp_template.fetchTemplate',
        args: {
          template_name: frm.doc.name
        },
        callback: function (res) {
          console.log(res)
          frappe.msgprint(res.message)
          // listview.refresh();
        }
      });
    });
  }
});
