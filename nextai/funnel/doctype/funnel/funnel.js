// Copyright (c) 2023, Hybrowlabs Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Funnel', {
	refresh: function (frm) {
		if (frm.doc.__unsaved && frm.doc.__islocal) {
			frm.toggle_display(['funnel_name'], true);
			frm.toggle_display(['funnel_preview'], false);
      console.log("frm.doc");
			return
		}
		frm.toggle_display(['funnel_name'], false);
		frm.toggle_display(['funnel_preview'], true);
		frappe.require(["/assets/nextai/node_modules/chatnext-ui/dist/index.css"])

		const workflowBuilder = document.createElement("workflow-builder")
		workflowBuilder.frm = frm

		const funnelPrefiew = document.querySelector('#funnel-preview')
		// funnelPrefiew.innerHTML = ``
		funnelPrefiew.appendChild(workflowBuilder)
	}
});
