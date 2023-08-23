frappe.ui.form.on("Web Form", {
  refresh(frm) {
    const formElement = document.getElementById("form_preview");
    var builder = new Formio.FormBuilder(
      document.getElementById("form_builder"),
      frm.doc.json_data ? JSON.parse(frm.doc.json_data) : {},
      {
        baseUrl: window.location.origin,
      }
    );

    builder.instance.on("change", function (build) {
      Formio.createForm(formElement, builder.instance.form);
    });
  },
});
