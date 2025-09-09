function onDocRefreshLoadMultiActions(frm) {
    frappe.call({
        method:
            'nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_assistant_multi_actions.get_permitted_multi_actions',
        args: {
            doctype: frm.doctype,
            docname: frm.docname,
        },
        callback: function (r) {
            if (window.__has_nextai__actions__ && !r?.message?.options_data) {
                frm.page.clear_actions_menu()
                window.__has_nextai__actions__ = 0
            }
            if (r.message) {
                const data = r.message

                let optionsList = JSON.parse(data.options_data)
                if (optionsList.length) {
                    frm.page.clear_primary_action()
                    window.__has_nextai__actions__ = 1
                }
                optionsList.forEach(function (option) {
                    frm.page.add_action_item(__(option), function () {
                        // Call the specified method with selected_option and data as arguments
                        frappe.call({
                            method:
                                'nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_assistant_multi_actions.select_event_from_options',
                            args: {
                                selected_option: option,
                                data: data,
                                doctype: frm.doctype,
                            },
                            callback: function (r) {
                                frm.refresh()
                                if (window?.trigger_chatnext_assistant && r.message?.session)
                                    window.trigger_chatnext_assistant(true, r.message?.session)
                                else
                                    frappe.msgprint(
                                        __(`${option} executed on ${r?.message?.docname || frm.doctype} (${frm.docname})`)
                                    )
                            },
                        })
                    })
                })
            }
        },
    })
}

frappe.call({
    method:
        'nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_assistant_multi_actions.get_doctype_list',
    callback: function (r) {
        if (r.message) {
            r.message.forEach(function (doctype_name) {
                // Add a custom button to each doctype
                frappe.ui.form.on(doctype_name, {
                    refresh: onDocRefreshLoadMultiActions,
                })
            })
        }
    },
})


function onDocRefreshResubmitApproval(frm) {
  frappe.call({
    method:
      'nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_dynamic_multi_actions.get_permitted_resubmit_approval',
    args: {
      doctype: frm.doctype,
      docname: frm.docname,
    },
    callback: function (r) {
      if (!(r && r.message)) return
      const data = r.message
      console.log('custom_allow_resubmit_approval:', data.custom_allow_resubmit_approval)},
  })
}
      
// this call is for showing Resubmit Approval button on DocType forms
frappe.call({
  method:
    'nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_dynamic_multi_actions.get_permitted_resubmit_approval_list',
  callback: function (r) {
    if (!(r && r.message)) return
    r.message.forEach(function (doctype_name) {
      frappe.ui.form.on(doctype_name, {
        refresh:onDocRefreshResubmitApproval,
      })
    })
  },
  })