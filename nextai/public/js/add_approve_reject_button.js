const onDocRefreshLoadRejectApproveButton = function (frm) {
    if (!frm.doctype || !frm.docname) return
    frappe.call({
        method:
            'nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_assistant_document_approval.get_approve_reject_list',
        args: {
            doc_type: frm.doctype,
            doc_name: frm.docname,
        },
        callback: function (r) {
            if (!r?.message?.length) return
            const firstApproveRequest = r.message[0]
            frm.dirty()
            const required_fields =
                firstApproveRequest?.required_fields
                    ?.split?.(',')
                    ?.map?.((rf) => rf.trim()) || []

            for (const field of required_fields) frm.set_df_property(field, 'reqd', 1)

            frm.add_custom_button(__('Approve'), async function () {
                if (frm.is_dirty()) await frm.save()
                frappe.call({
                    method:
                        'nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_assistant_document_approval.approve_reject',
                    args: {
                        approved: true,
                        docname: firstApproveRequest.name,
                    },
                    callback: function (r) {
                        frm.refresh()
                        if (window?.trigger_chatnext_assistant && r.message?.session)
                            window.trigger_chatnext_assistant(true, r.message?.session)
                        else frappe.msgprint(__(`Approved ${frm.doctype} (${frm.docname})`))
                    },
                })
            })
            frm.add_custom_button(__('Reject'), function () {
                frappe.call({
                    method:
                        'nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_assistant_document_approval.approve_reject',
                    args: {
                        approved: false,
                        docname: firstApproveRequest.name,
                    },
                    callback: function (r) {
                        frm.refresh()
                        if (window?.trigger_chatnext_assistant && r.message?.session)
                            window.trigger_chatnext_assistant(true, r.message?.session)
                        else frappe.msgprint(__(`Rejected ${frm.doctype} (${frm.docname})`))
                    },
                })
            })
        },
    })
}

frappe.call({
    method:
        'nextai.nextai.doctype.cn_doc_approval.cn_doc_approval.get_doctype_list',
    callback: function (r) {
        if (r.message) {
            r.message.forEach(function (doctype_name) {
                // Add a custom button to each doctype
                frappe.ui.form.on(doctype_name, {
                    refresh: onDocRefreshLoadRejectApproveButton,
                })
            })
        }
    },
})
