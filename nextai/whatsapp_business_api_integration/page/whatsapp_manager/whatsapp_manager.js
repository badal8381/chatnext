frappe.pages['whatsapp_manager'].on_page_load = function(wrapper) {
	var page = frappe.ui.make_app_page({
		parent: wrapper,
		title: "",
		single_column: true
	});
	page.parent.innerHTML = "<h1>Hello</h1>"
}