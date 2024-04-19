const showFunnelBuilderDeniedDialog = () => {
  var modal = new frappe.ui.Dialog({
    title: __('Access Denied'),
    fields: [
      {
        fieldname: 'message',
        fieldtype: 'HTML',
        options: 'You do not have access to view this page.',
      },
    ],
    primary_action: function () {
      modal.hide()
    },
    primary_action_label: __('OK'),
  })
  modal.show()
}

frappe.pages['funnel-builder'].on_page_load = function (wrapper) {
  fetch('/api/resource/Funnel')
    .then((resp) => resp.json())
    .then((data) => {
      if (data?.data?.length) {
        const builder = document.createElement('funnel-builder')
        wrapper.appendChild(builder)
      } else {
        frappe.call({
          method: 'nextai.funnel.doctype.funnel.funnel.check_funnel_permission',
          callback: function (response) {
            if (response.message) {
              const builder = document.createElement('funnel-builder')
              wrapper.appendChild(builder)
            } else {
              showFunnelBuilderDeniedDialog()
            }
          },
        })
      }
    })
}
