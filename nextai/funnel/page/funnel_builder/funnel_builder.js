frappe.pages['funnel-builder'].on_page_load = function(wrapper) {
	// var page = frappe.ui.make_app_page({
	// 	parent: wrapper,
	// 	title: 'Funnel Bulider',
	// 	single_column: true
	// });
	const builder= document.createElement("workflow-builder")
	wrapper.appendChild(builder)
}