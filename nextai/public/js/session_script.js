frappe.ui.form.on('User', {
    refresh(frm) {
        // your code here
        frm.add_custom_button(__("Generate Session"), function() {
            frappe.call({
                method:"nextai.utils.create_session",
                type: "POST",
                args: {user:frm.docname},
                callback: function(r) {
                    frappe.msgprint("sessionid: "+ r.message)
                }
            });
        })

    }
})