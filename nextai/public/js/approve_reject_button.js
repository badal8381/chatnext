frappe.call({
  method: 'frappe.client.get_list',
  args: {
    doctype: 'DocType',
    fields: ['name'],
    limit_page_length: 0,
  },
  callback: function (r) {
    if (r.message) {
      r.message.forEach(function (d) {
        // Add a custom button to each doctype
        frappe.ui.form.on(d.name, {
          refresh: function (frm) {
            frappe.call({
              method: 'frappe.client.get_list',
              args: {
                doctype: 'CN Doc Approval',
                fields: ['name'],
                filters: {
                  doc_type: frm.doctype,
                  doc_name: frm.docname,
                  user: frm.user,
                  status: 'pending',
                },
                limit_page_length: 0,
              },
              callback: function (r) {
                if (!r?.message?.length) return
                console.log(frm.doctype, frm.docname)
                frm.add_custom_button(__('Approve'), function () {
                  // nextai.nextai.doctype.cn_doc_approval.cn_doc_approval.approve_reject
                  frappe.call({
                    method:
                      'nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_assistant_document_approval.approve_reject',
                    args: {
                      approved: true,
                      docname: r.message[0].name,
                    },
                    callback: function (r) {
                      frm.refresh()
                      if (
                        window?.trigger_chatnext_assistant &&
                        r.message?.session
                      )
                        window.trigger_chatnext_assistant(
                          true,
                          r.message?.session
                        )
                      else
                        frappe.msgprint(
                          __(`Approved ${frm.doctype} ${frm.docname}`)
                        )
                    },
                  })
                })
                frm.add_custom_button(__('Reject'), function () {
                  frappe.call({
                    method:
                      'nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_assistant_document_approval.approve_reject',
                    args: {
                      approved: false,
                      docname: r.message[0].name,
                    },
                    callback: function (r) {
                      frm.refresh()
                      if (
                        window?.trigger_chatnext_assistant &&
                        r.message?.session
                      )
                        window.trigger_chatnext_assistant(
                          true,
                          r.message?.session
                        )
                      else
                        frappe.msgprint(
                          __(`Rejected ${frm.doctype} ${frm.docname}`)
                        )
                    },
                  })
                })
              },
            })
          },
        })
      })
    }
  },
})
