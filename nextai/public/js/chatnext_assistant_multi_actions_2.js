function onDocRefreshLoadMultiActions(frm) {
    frappe.call({
        method: "nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_assistant_multi_actions.get_permitted_multi_actions",
        args: {
            doctype: frm.doctype,
            docname: frm.docname,
        },
        callback: function (r) {
            if (r.message) {
                const data = r.message
                const showAsButtons = data.show_as_buttons;
               
                let optionsList = JSON.parse(data.options_data);

                optionsList.forEach(function (option) {
                    frm.add_custom_button(__(option), function () {
                        // Call the specified method with selected_option and data as arguments
                        frappe.call({
                            method:
                                'nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_assistant_multi_actions.select_event_from_options',
                            args: {
                                selected_option: option,
                                data: data
                            },
                            callback: function (r) {
                                frm.refresh()
                                if (window?.trigger_chatnext_assistant && r.message?.session)
                                    window.trigger_chatnext_assistant(true, r.message?.session)
                                  else frappe.msgprint(__(`${option} the ${frm.doctype} (${frm.docname}) by you.`))
                            },
                        })
                    }, showAsButtons ? null : __("Actions2"));

                });

            }

        },
    })
}


frappe.call({
    method:
        'nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_assistant_multi_actions.get_doctype_list',
    callback: function (r) {
        if (r.message) {
            r.message.forEach(function (doctype_name) {
                // Add a custom button to each doctype
                frappe.ui.form.on(doctype_name, {
                    refresh: onDocRefreshLoadMultiActions,
                })
            })
        }
    },
})
