frappe.pages['doctype-permission-manager'].on_page_load = function (wrapper) {
    document.title = 'Doctype Permission Manager'
    const permissionManager = document.createElement('permission-manager')
    wrapper.append(permissionManager)
}
