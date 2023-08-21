frappe.listview_settings['WhatsApp Template'] = {

  onload: function (listview) {
    listview.page.add_menu_item(__("Fetch templates from meta"), function () {
      frappe.call({
        method: 'nextai.whatsapp_business_api_integration.doctype.whatsapp_template.whatsapp_template.fetch',
        callback: function (res) {
          frappe.msgprint(res.message)
          listview.refresh();
        }
      });
    });
  }
};
