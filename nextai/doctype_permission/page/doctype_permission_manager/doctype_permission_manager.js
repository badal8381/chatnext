frappe.pages['doctype-permission-manager'].on_page_load = function (wrapper) {
    const permissionManager = document.createElement('permission-manager')
    wrapper.append(permissionManager)
}
