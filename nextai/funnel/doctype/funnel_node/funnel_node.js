// Copyright (c) 2023, Hybrowlabs Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Funnel Node', {
    refresh: function (frm) {
        window.Formio.icons = 'fontawesome';
        const formElement = document.getElementById('form_preview')
        var builder = new Formio.FormBuilder(document.getElementById("form_builder"), JSON.parse(frm.doc.form_data), {
            baseUrl: window.location.origin,
        });
        builder.instance.on('change', function (build) {
            cur_frm.set_value('form_data', JSON.stringify(builder.instance.form, null, 2))
            Formio.createForm(formElement, builder.instance.form)
        });

        Formio.createForm(formElement, JSON.parse(frm.doc.form_data)).then(function (form) {
            console.log("form", form)
            form.on('change', function () {
                console.log(form.submission)
            });
        });
    }
});
