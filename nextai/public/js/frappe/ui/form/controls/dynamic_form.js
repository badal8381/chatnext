frappe.ui.form.ControlDynamicForm = class ControlDynamicForm extends frappe.ui.form.ControlJSON {
  make_input() {
    if (this.editor) return;
    this.load_lib().then(() => this.make_ace_editor());
    this.$wrapper.find(`.clearfix`).after(`<div class=\"form\"></div>`)
    this.$wrapper.find(".control-input-wrapper").addClass("d-none");
    window.Formio.createForm(this.$wrapper.find('.form')[0], JSON.parse(this.df.options))
  }
}