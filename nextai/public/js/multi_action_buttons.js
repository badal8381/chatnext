// Fetch a list of 'CN Doc Funnel Actions' with the status 'pending' and get all fields for each document
frappe.db.get_list("CN Doc Funnel Actions", { filters: { status: 'pending' }, fields: '*' }).then((res) => {
    
    res.forEach(function (data) {
        frappe.ui.form.on(data.doc_type, {
            
            // Add a custom refresh event listener to the specified doc_type
            refresh: function (frm) {
               
                // Check if the current form's document name matches the doc_name from the data
                if (frm.docname == data.doc_name) {
                    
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
                                    
                                    frappe.msgprint(__("Refreshing..."));
                                    window.location.reload();

                                },
                            })
                        }, __("Actions"));
                    });
                }

            }
        });
    })
});
