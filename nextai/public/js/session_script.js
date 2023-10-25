frappe.ui.form.on('User', {
    refresh(frm) {
        // your code here
        frm.add_custom_button(__("Generate Session"), function() {
            frappe.call({
                method:"nextai.utils.create_session",
                type: "POST",
                args: {user:frm.docname, host: window.location.origin},
                callback: function(r) {
                    // +'&host='+encodeURIComponent(window.location.origin)
                    frappe.msgprint("sessionid: \n"+ r.message)
                }
            });
        })

    }
})
