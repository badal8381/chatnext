// Copyright (c) 2023, Hybrowlabs Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Funnel', {
	refresh: function(frm) {
		frm.page.wrapper[0].innerHTML = "<h1>Hello</h1>"+JSON.stringify(frm.doc)
	}
});
