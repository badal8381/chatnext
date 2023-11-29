// Copyright (c) 2023, Hybrowlabs Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on("Funnel Node", {
  refresh: function (frm) {
    const formElement = document.getElementById("funnel_form_builder");

    const el = document.createElement("funnel-form-renderer");
    el.frm = frm;
    formElement.appendChild(el);
  },
});
