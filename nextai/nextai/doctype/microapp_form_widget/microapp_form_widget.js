// Copyright (c) 2023, Hybrowlabs Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on("Microapp Form Widget", {
    refresh(frm) {

        const customProvider = {
            customBase64: function customBase64() {
              return {
                title: 'CustomBase64',
                name: 'customBase64',
                uploadFile: async (file, fileName) => {
                    console.log({file, fileName});
                    return "test";
                },
                downloadFile(file) {
                  // Return the original as there is nothing to do.
                  return Promise.resolve(file);
                },
              };
            },
          };

        Formio.Providers.addProviders("storage",customProvider)
    },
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
