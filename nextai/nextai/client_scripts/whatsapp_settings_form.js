frappe.ui.form.on("Whatsapp Settings", {
    onload: async function (frm) {
        frm.page.sidebar?.remove();

    },
    refresh: async function (frm) {
        frappe
            .require(["/assets/nextai/node_modules/chatnext-ui/dist/index.css"])
            .then(() => {
                const container = document.querySelector('#form-builder-div');
                const formBuilder = document.createElement('whatsapp-doctype-selector');
                formBuilder.id = "form-builder";
                formBuilder.frm = frm;
                container.appendChild(formBuilder);
            });
    },
    // doctypes: async function (frm) {
    //     const FormBuilder = document.querySelector("#form-builder");
    //     if (FormBuilder) {
    //         FormBuilder.frm = frm;
    //     }
    // },
});
