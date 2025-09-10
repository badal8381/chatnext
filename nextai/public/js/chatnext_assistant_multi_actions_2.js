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
    method: 'nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_dynamic_multi_actions.get_permitted_resubmit_approval',
    args: { doctype: frm.doctype, docname: frm.docname },
    callback: function (r) {
      const data = r?.message
      if (!data) {
        if (frm.__resubmit_primary_set__) {
          frm.page.clear_primary_action()
          frm.__resubmit_primary_set__ = false
        }
        return
      }

      if (!frm.__resubmit_primary_set__) {
        frm.page.set_primary_action(__('Resubmit Approval'), function () {
          frappe.confirm(__('Re-initiate approval for this record?'), function () {
            frappe.dom.freeze(__('Re-initiating…'))
            frappe.call({
              method: "nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_dynamic_multi_actions.resubmit_approval_event",
              args: {
                doctype: frm.doctype,
                docname: frm.docname,
                data: data,
              },
              callback: function (res) {
                frappe.dom.unfreeze()
                const m = res?.message
                if (m?.ok) {
                  frappe.show_alert({ message: __('Approval re-initiated. New ToDo: {0}', [m.new_todo]), indicator: 'green' })
                  frm.reload_doc()
                } else {
                  frappe.msgprint(__('Unexpected response.'))
                }
              },
              error: function (e) {
                frappe.dom.unfreeze()
                frappe.msgprint({ title: __('Re-initiation Failed'), message: __(e?.message || 'Something went wrong'), indicator: 'red' })
              }
            })
          })
        })
        frm.__resubmit_primary_set__ = true
      }
    },
  })
}

// Register listeners for doctypes where this should show
frappe.call({
  method: 'nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_dynamic_multi_actions.get_permitted_resubmit_approval_list',
  callback: function (r) {
    (r?.message || []).forEach(function (doctype_name) {
      frappe.ui.form.on(doctype_name, { refresh: onDocRefreshResubmitApproval })
    })
  },
})
