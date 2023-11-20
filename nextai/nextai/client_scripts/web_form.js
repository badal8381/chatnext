frappe.ui.form.on("Web Form", {
  onload: async function (frm) {
    frm.page.sidebar?.remove();
  },
  refresh: async function (frm) {
    setTimeout(() => {
      frm.remove_custom_button("Get Fields");
    }, 10);

    frappe
      .require(["/assets/nextai/node_modules/chatnext-ui/dist/index.css"])
      .then(() => {
        const FormBuilder = document.querySelector("#web_form_form_builder");
        const formEl = document.createElement("form-builder")
        formEl.id = "form-builder"
        formEl.frm = frm
        FormBuilder.appendChild(formEl)
      });
  },
  doc_type: async function (frm) {
    const FormBuilder = document.querySelector("#form-builder");
    if (FormBuilder) {
      FormBuilder.frm = frm;
    }
  },
});
