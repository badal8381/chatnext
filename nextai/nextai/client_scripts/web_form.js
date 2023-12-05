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

    const iframeWidth = 860
    const iframeHeight = 500
    const documentName = frm.doc.name
    const docType = frm.doc.doc_type
    const baseUrl = `${window.location.origin}/form-embed?web_form_name=${documentName}&doctype=${docType}`

    const iframeCode = `  <iframe
    width="${iframeWidth}"
    height="${iframeHeight}"
    src="${baseUrl}"
    frameborder="0"
    scrolling="no"
    allowfullscreen
    seamless="seamless"
  ></iframe>`

    frm.set_value('custom_iframe_code_snippet', iframeCode)
  },
  doc_type: async function (frm) {
    const FormBuilder = document.querySelector('#form-builder')
    if (FormBuilder) {
      FormBuilder.frm = frm
    }
  },
})
