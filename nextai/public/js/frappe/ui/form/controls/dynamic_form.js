frappe.ui.form.ControlDynamicForm = class ControlDynamicForm extends frappe.ui.form.ControlJSON {
  make_input() {
    if (this.editor) return;
    this.load_lib().then(() => this.make_ace_editor());
    this.$wrapper.find(`.clearfix`).after(`<div class=\"form\"></div>`)
    this.$wrapper.find(`.form`).html('')
    this.$wrapper.find(".control-input-wrapper").addClass("d-none");
    window.Formio.createForm(this.$wrapper.find('.form')[0], JSON.parse(this.df.options || this.value)).then((form_instance) => {
      form_instance.submission = {data: JSON.parse(this.value || '{}').data}
      if (cur_frm.doc.docstatus === 1) {
        form_instance.setDisabled(true)
      }
      form_instance.on("change", ({data}) => {
        console.log("changed", data);
        if (JSON.stringify(data) !== JSON.stringify(JSON.parse(this?.value || '{}')?.data || {})) {
          this.set_value(JSON.stringify({...JSON.parse(this.value), data: data}, null, 2));
        }
      })
    })
  }
}