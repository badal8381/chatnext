// Copyright (c) 2023, Hybrowlabs Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Funnel', {
  refresh: function (frm) {
    if (!frm.doc.id) {
      const btn = frm.add_custom_button('Open Builder', () => {
        // # move to the route
        window.open(
          '/app/funnel-builder?page_type=funnel_builder&name=' +
            encodeURIComponent(frm.doc.name)
        )
      })
    }
  },
})
