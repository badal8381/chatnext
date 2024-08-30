// Copyright (c) 2024, Hybrowlabs Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on("CN PW Whatsapp Message", {
	refresh(frm) {
       if (frm.doc.type === "Outgoing" && !frm.doc.message_id) {
      const btn = frm.add_custom_button("Send Message", () => {
        frm
          .call({
            doc: frm.doc,
            method: "send",
            btn,
          })
          .then((m) => frm.refresh())
      })
    }
	},
});
