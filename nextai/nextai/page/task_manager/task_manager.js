frappe.pages['task_manager'].on_page_load = function(wrapper) {
	var page = frappe.ui.make_app_page({
		parent: wrapper,
		title: 'Task Manager',
		single_column: true
	});

	frappe.db.get_doc("Custom HTML Block", "Task Manager").then((doc) => {	
		console.log(doc);
			
		frappe.create_shadow_element(page.parent, doc.html, doc.style, doc.script);
	})

		// frappe.create_shadow_element(page.parent, frm.doc.html, frm.doc.style, frm.doc.script);
}