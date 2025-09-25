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

      if (r && r.message) {
        const data = r.message
        console.log('custom_allow_revoke:', data.custom_allow_revoke)

        let optionsList = []
        try {
          optionsList = JSON.parse(data.options_data || '[]')
        } catch (e) {
          console.warn('options_data is not valid JSON', e)
        }

        if (Array.isArray(optionsList) && optionsList.length) {
          frm.page.clear_primary_action()
          window.__has_nextai__actions__ = 1

          optionsList.forEach(function (option) {
            frm.page.add_action_item(__(option), function () {
              frappe.call({
                method:
                  'nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_assistant_multi_actions.select_event_from_options',
                args: {
                  selected_option: option,
                  data: data,
                  doctype: frm.doctype,
                },
                callback: function (r2) {
                  frm.refresh()
                  if (window?.trigger_chatnext_assistant && r2?.message?.session) {
                    window.trigger_chatnext_assistant(true, r2.message.session)
                  } else {
                    frappe.msgprint(
                      __('{0} executed on {1} ({2})', [
                        option,
                        r2?.message?.docname || frm.doctype,
                        frm.docname,
                      ])
                    )
                  }
                },
              })
            })
          })
        }
      }
    },
  })
}

frappe.call({
  method:
    'nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_assistant_multi_actions.get_doctype_list',
  callback: function (r) {
    if (!(r && r.message)) return
    r.message.forEach(function (doctype_name) {
      frappe.ui.form.on(doctype_name, {
        refresh: onDocRefreshLoadMultiActions,
      })
    })
  },
})

function onDocRefreshLoadDynamicMultiActions(frm) {
    frappe.call({
    method:
      'nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_dynamic_multi_actions.get_permitted_revoke_actions',
    args: {
      doctype: frm.doctype,
      docname: frm.docname,
    },
    callback: function (r) {
      if (!(r && r.message)) return
      const data = r.message
      console.log('custom_allow_revoke:', data.custom_allow_revoke)

      // === NEW: Single primary "Revoke" button (no Actions dropdown) ===
      if (data.custom_allow_revoke) {
        if (!frm.__revoke_primary_set__) {
          frm.page.set_primary_action(__('Revoke'), function () {
            frappe.confirm(
              __('Are you sure you want to revoke this action?'),
              function on_yes() {
                frappe.call({
                  method:
                    data.revoke_method ||
                    'nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_dynamic_multi_actions.revoke_event',
                  freeze: true,
                  freeze_message: __('Revoking...'),
                  args: {
                    doctype: frm.doctype,
                    docname: frm.docname,
                    data: data,
                  },
                  callback: function (res) {
                    frm.refresh()
                    const m = res?.message
                    if (window?.trigger_chatnext_assistant && m?.session) {
                      window.trigger_chatnext_assistant(true, m.session)
                    } else {
                      frappe.msgprint(
                        __('Revoked for {0} ({1})', [frm.doctype, frm.docname])
                      )
                    }
                  },
                  error: function (err) {
                    frappe.msgprint({
                      title: __('Revoke Failed'),
                      message: __(err?.message || 'Something went wrong'),
                      indicator: 'red',
                    })
                  },
                })
              }
            )
          })
          frm.__revoke_primary_set__ = true
        }
      } else {
        if (frm.__revoke_primary_set__) {
          frm.page.clear_primary_action()
          frm.__revoke_primary_set__ = false
        }
      }
    },
  })
}

frappe.call({
  method:
    'nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_dynamic_multi_actions.get_doctype_list',
  callback: function (r) {
    if (!(r && r.message)) return
    r.message.forEach(function (doctype_name) {
      frappe.ui.form.on(doctype_name, {
        refresh: onDocRefreshLoadDynamicMultiActions,
      })
    })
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
