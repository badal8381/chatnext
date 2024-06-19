frappe.ui.form.CustomForm = class CustomForm extends frappe.ui.form.Form {
  constructor(...args) {
    super(...args)
  }
  savesubmit(btn, callback, on_error) {
    return new Promise((resolve, reject) => {
      var me = this
      frappe
        .call({
          method:
            'nextai.funnel.doctype.funnel_task.api.get_on_submit_assistant_trigger_list',
          args: {
            doctype: me?.doctype || '',
          },
          callback: (r) => {
            resolve(r)
          },
          error: (e) => {
            console.error(
              'get_on_submit_assistant_trigger_list API error :- ',
              e
            )
            reject(e)
          },
        })
        .then(async (r) => {
          if (r?.message && r?.message?.length > 0) {
            const trigger_name = r?.message[0]?.name

            await frappe.call({
              method:
                'nextai.funnel.doctype.funnel_task.triggers.on_submit_assistant_trigger.trigger',
              args: {
                trigger_name: trigger_name,
                variables: JSON.stringify({
                  doctype: me.doctype,
                  docname: me.docname,
                  doc: me.doc,
                }),
              },
              callback: (r) => {
                const session_id = r.message?.session || ''
                if (window?.trigger_chatnext_assistant)
                  window.trigger_chatnext_assistant(true, session_id)
              },
            })
            return
          }

          this.validate_form_action('Submit')
          frappe.confirm(
            __('Permanently Submit {0}?', [this.docname]),
            function () {
              frappe.validated = true
              me.script_manager.trigger('before_submit').then(function () {
                if (!frappe.validated) {
                  return me.handle_save_fail(btn, on_error)
                }

                me.save(
                  'Submit',
                  function (r) {
                    if (r.exc) {
                      me.handle_save_fail(btn, on_error)
                    } else {
                      frappe.utils.play_sound('submit')
                      callback && callback()
                      me.script_manager
                        .trigger('on_submit')
                        .then(() => resolve(me))
                        .then(() => {
                          if (frappe.route_hooks.after_submit) {
                            let route_callback = frappe.route_hooks.after_submit
                            delete frappe.route_hooks.after_submit
                            route_callback(me)
                          }
                        })
                    }
                  },
                  btn,
                  () => me.handle_save_fail(btn, on_error),
                  resolve
                )
              })
            },
            () => me.handle_save_fail(btn, on_error)
          )
        })
    })
  }
}

frappe.ui.form.Form = frappe.ui.form.CustomForm
