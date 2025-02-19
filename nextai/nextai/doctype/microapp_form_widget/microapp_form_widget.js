// Copyright (c) 2023, Hybrowlabs Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on("Microapp Form Widget", {
    // refresh(frm) {

    // },
    onload: function (frm) {
        const formBuilder = document.createElement('form-builder');
        formBuilder.id = 'form-builder';
        formBuilder.frm = frm;
        frm.fields_dict.form_builder.$wrapper.html('');
        frm.fields_dict.form_builder.wrapper.appendChild(formBuilder);
    },
    doc_type: function (frm) {
        console.log("doc_type called");
        const formBuilder = document.querySelector('#form-builder');
        if (formBuilder) {
            formBuilder.frm = frm;
        }
    },
});
