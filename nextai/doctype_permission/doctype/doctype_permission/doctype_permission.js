frappe.ui.form.on("DocType Permission", {
    // setup(frm) {
    //     frm.trigger('update_field_options');
    // },
    refresh(frm) {
        frm.trigger('update_field_options');
    },
    ref_doctype(frm) {
        frm.trigger('update_field_options');
    },
    update_field_options(frm) {
        if (!frm.doc.ref_doctype) return
        frappe.call('nextai.api.get_doc_fields_list.get_doc_fields_list', {doctype: frm.doc.ref_doctype}).then(r => {
            const options = r.message?.map(o => o.value) || [];
            console.log(options)
            frm.fields_dict['field_permissions'].grid.update_docfield_property('field', 'options', options);
            frm.fields_dict['field_permissions'].grid.refresh()
            frm.refresh_field('field_permissions');
        });
    },
});


frappe.ui.form.on("Doctype Field Permission", {});

