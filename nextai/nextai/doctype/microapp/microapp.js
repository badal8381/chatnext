// Copyright (c) 2023, Hybrowlabs Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on("Microapp", {
	refresh(frm) {

	},
    onload: function (frm) {

        if (frm.is_new() && frm.roles_editor) {
            frm.roles_editor.reset();
        }

        if (!frm.is_new()) {
            if (!frm.roles_editor) {
                console.log("roles editor not found");
                const role_area = $('<div class="role-editor">').appendTo(
                    frm.fields_dict.roles_html.wrapper
                );
                frm.roles_editor = new frappe.RoleEditor(
                    role_area,
                    frm,
                    1
                );
            } else {
                frm.roles_editor.show();
            }
        }
    }
});

