frappe.pages['whatsapp'].on_page_load = function(wrapper) {
	var page = frappe.ui.make_app_page({
		parent: wrapper,
		title: "",
	});
	$('.navbar').hide();
	$('.page-head').hide();

  frappe.require(["/assets/nextai/node_modules/chatnext-ui/dist/index.css"]).then(() => {
    page.parent.innerHTML = "<whatsapp-web></whatsapp-web>"
  })
}