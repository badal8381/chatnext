const setIframeValue = (frm) => {
  const iframeWidth = 860
  const iframeHeight = 500
  const documentName = frm.doc.route
  const docType = frm.doc.doc_type
  const baseUrl = `${
    window.location.origin
  }/form-embed?web_form_name=${documentName}${
    docType ? '&doctype=' + docType : ''
  }`

  const iframeCode = `<iframe
  width="${iframeWidth}"
  height="${iframeHeight}"
  src="${baseUrl}"
  frameborder="0"
  scrolling="no"
  allowfullscreen
  seamless="seamless"
></iframe>`

  frm.set_value('custom_iframe_code_snippet', iframeCode)
  frm.refresh_field('custom_iframe_code_snippet')
}

frappe.ui.form.on('Web Form', {
  refresh: async function (frm) {
    setTimeout(() => {
      frm.remove_custom_button('Get Fields')
    }, 10)
    frm.set_df_property('web_form_fields', 'hidden', 1)
    frappe
      .require(['/assets/nextai/node_modules/chatnext-ui/dist/index.css'])
      .then(() => {
        const FormBuilder = document.querySelector('#web_form_form_builder')
        const formEl = document.createElement('form-builder')
        formEl.id = 'form-builder'
        formEl.frm = frm
        FormBuilder.appendChild(formEl)
      })
    setIframeValue(frm)
  },
  doc_type: async function (frm) {
    const FormBuilder = document.querySelector('#form-builder')
    if (FormBuilder) {
      FormBuilder.frm = frm
    }
    setIframeValue(frm)
  },
  route: async function (frm) {
    setIframeValue(frm)
  },
})
