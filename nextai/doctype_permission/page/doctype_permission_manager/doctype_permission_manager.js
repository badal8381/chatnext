frappe.pages['doctype-permission-manager'].on_page_load = function (wrapper) {
    const page = frappe.ui.make_app_page({
        parent: wrapper,
        title: 'Doctype Permission Manager',
        single_column: true
    });
    const permissionManager = document.createElement('permission-manager')
    page.body.append(permissionManager)
}
