frappe.ui.form.Toolbar = class Toolbar extends frappe.ui.form.Toolbar {
  make_menu_items() {
    let me = this,
      doctype = this.frm.doctype,
      docname = this.frm.docname,
      menu_items = super.make_menu_items()

    console.log('-----')
    window.cur_frm.add_custom_button(__('Generate Session'), function () {
      frappe.call({
        method: 'nextai.utils.create_session',
        type: 'POST',
        args: { user: frm.docname, host: window.location.origin },
        callback: function (r) {
          // +'&host='+encodeURIComponent(window.location.origin)
          frappe.msgprint('sessionid: \n' + r.message)
        },
      })
    })

    console.log('-----')
    frappe.call({
      method:
        'nextai.whatsapp_business_api_integration.doctype.whatsapp_template.send_to_whatsapp.get_print_formats',
      args: {
        doctype: doctype,
      },
      callback: function (response) {
        const printFormats =
          response?.message
            ?.map((item) => {
              return item?.name || ''
            })
            ?.filter((item) => Boolean(item)) || []
        printFormats.unshift('Standard')
        console.log('-----')
        me.page.add_menu_item(
          __('Send to whatsapp'),
          function () {
            const d = new frappe.ui.Dialog({
              title: 'Enter details',
              fields: [
                {
                  label: 'Doctype',
                  fieldname: 'doctype',
                  fieldtype: 'Link',
                  options: 'DocType',
                  default: doctype,
                  reqd: 1,
                },
                {
                  label: 'Name',
                  fieldname: 'docname',
                  fieldtype: 'Dynamic Link',
                  options: 'doctype',
                  default: docname,
                  reqd: 1,
                },
                {
                  label: 'Whatsapp Template',
                  fieldname: 'whatsapp_template',
                  fieldtype: 'Link',
                  options: 'WhatsApp Template',
                  reqd: 1,
                },
                {
                  fieldname: 'print_format',
                  fieldtype: 'Select',
                  label: 'Print Format',
                  options: printFormats,
                  reqd: 1,
                },
                {
                  label: 'Contact',
                  fieldname: 'contact',
                  fieldtype: 'Link',
                  options: 'Contact',
                  reqd: 1,
                },
              ],
              primary_action_label: 'Submit',
              primary_action(values) {
                const el = document.createElement('whatsapp-template')
                el.templateName = values.whatsapp_template
                el.isDocumentAdded = true
                const templateDialog = new frappe.ui.Dialog({
                  title: 'Enter template content',
                  fields: [
                    {
                      fieldtype: 'HTML',
                      fieldname: 'test_only',
                      value: el.innerHTML,
                      default: el.innerHTML,
                    },
                  ],
                })
                el.sendFallback = (templateMsg, arg) => {
                  templateDialog.hide()
                  frappe.call({
                    method:
                      'nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message.send_doctype_print',
                    args: {
                      doctype: values.doctype,
                      doctype_name: values.docname,
                      contact_name: values.contact,
                      print_format: values.print_format,
                      template_name: arg?.template || '',
                      template_data: arg?.template_data || '',
                    },
                    callback: function (res) {
                      if (res?.message && res.message === 'done') {
                        templateDialog.hide()
                      }
                    },
                  })
                }
                el.hideCloseButton = true
                templateDialog.fields_dict.test_only.$wrapper.html(el)
                templateDialog.show()
                d.hide()
              },
            })
            d.show()
          },
          true
        )
      },
    })

    return menu_items
  }
}
