frappe.ui.form.ControlFormBuilder = class ControlFormBuilder extends frappe.ui.form.ControlJSON {
  make_input() {
    if (this.editor) return;
    this.load_lib().then(() => this.make_ace_editor());
    this.$wrapper.find(`.clearfix`).after(`<div class=\"form-builder\"></div>
     <div class="w-100 d-flex justify-content-end">
<button id="collpse-btn" class="btn btn-default btn-xs btn-edit my-5 px-5">
  ${__("Edit")} ${frappe.utils.icon("edit")}
</button>
    </div>

`);
    this.$wrapper.find(".control-input-wrapper").addClass("d-none");


    this.$wrapper.find("#collpse-btn").click(() => {
      this.$wrapper.find(".control-input-wrapper").toggleClass("d-none");
    })
    const form_builder = this.$wrapper.find(".form-builder");
    window.Formio.builder(form_builder.get(0), JSON.parse(this.value || '{}')).then((builder_instance) => {
      builder_instance.on("change", (f) => {
        console.log("changed", f);
        this.set_value(JSON.stringify(f, null, 2));
      })
    });
  }
}