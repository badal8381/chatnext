const onDocRefreshLoadDocTriggerButtons = function (frm) {
    frappe.call({
        method:
            'nextai.funnel.doctype.funnel_task.assistant_api.get_chatnext_assistant_private_doc_trigger_list',
        args: {
            doctype: frm.doctype,
        },
        callback: function (r) {
            if (!r?.message?.length) return
            for (const trigger of r.message) {
                const triggerData = JSON.parse(trigger.data)
                if (triggerData.visiblity_condition) {
                    const docValue = frm.doc[triggerData.doc_field] ?? ''
                    const targetValues = triggerData?.field_values?.split(',').map(s => s.trim()) ?? []
                    if (targetValues.indexOf(String(docValue)) === -1)
                        continue
                }
                const button_label = trigger.button_label || triggerData.name_of_action
                frm.add_custom_button(__(button_label), async function () {
                    frappe.call({
                        type: 'POST',
                        method:
                            'nextai.funnel.doctype.funnel_task.triggers.chatnext_assistant_trigger.trigger',
                        args: {
                            definition_name: trigger.name,
                            variables: {
                                doctype: frm.doctype,
                                docname: frm.docname,
                                l: true,
                            },
                        },
                        callback: function (r) {
                            if (!r?.message) return
                            const session_id = r.message?.session || ''
                            if (window?.trigger_chatnext_assistant)
                                window.trigger_chatnext_assistant(true, session_id)
                        },
                    })
                })
            }
        },
    })
}

const onDocRefreshLoadOnSubmitOverride = function (frm) {

    if (frm.doc.docstatus !== 0) return
    if (!frm.perm.some(p => p.submit === 1)) return
    if (frm.is_new()) return
    frappe.call({
        method:
            'nextai.funnel.doctype.funnel_task.api.get_on_submit_assistant_trigger_list',
        args: {
            doctype: frm?.doctype || '',
        },
        callback: (r) => {
            if (r?.message?.length > 0) {
                const firstTrigger = r?.message[0]
                const trigger_name = firstTrigger?.name
                const triggerData = JSON.parse(firstTrigger?.data)
                const submitButtonLabel = triggerData?.change_submit_button_label
                    ? triggerData?.submit_button_label
                    : ''
                frm.page.set_primary_action(submitButtonLabel || 'submit', () => {
                    frappe.call({
                        method:
                            'nextai.funnel.doctype.funnel_task.triggers.on_submit_assistant_trigger.trigger',
                        args: {
                            trigger_name: trigger_name,
                            variables: JSON.stringify({
                                doctype: frm.doctype,
                                docname: frm.docname,
                                doc: frm.doc,
                            }),
                        },
                        callback: (r) => {
                            const session_id = r.message?.session || ''
                            if (window?.trigger_chatnext_assistant)
                                window.trigger_chatnext_assistant(true, session_id)
                        },
                    })
                })
            }
        },
    })
}

// TODO: move all other common on refresh overrides

frappe.ui.form.CustomForm = class CustomForm extends frappe.ui.form.Form {
    constructor(...args) {
        super(...args)
    }

    refresh(...args) {
        super.refresh(...args)
        const all_refresh_overrides = [
            onDocRefreshLoadDocTriggerButtons,
            onDocRefreshLoadOnSubmitOverride,
        ]
        for (const refreshOverride of all_refresh_overrides) {
            try {
                refreshOverride(this, ...args)
            } catch (e) {
                console.log(e)
            }
        }
    }
}

frappe.ui.form.Form = frappe.ui.form.CustomForm
