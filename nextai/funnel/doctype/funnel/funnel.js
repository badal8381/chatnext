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
      .then(() => {
        const workflowBuilder = document.createElement("workflow-builder")
        workflowBuilder.frm = frm
        console.log(frm)
        const funnelPreview = document.querySelector('#funnel-preview')
        funnelPreview.innerHTML = ``
        funnelPreview.appendChild(workflowBuilder)

        const formPage = document.querySelector("#page-Funnel > div.container.page-body > div.page-wrapper > div > div.row.layout-main > div > div.layout-main-section > div:nth-child(2) > div > div > div.form-page")
        formPage.style.position = "relative"
        formPage.style.overflow = "hidden"
        document.querySelector("#page-Funnel > div.container.page-body > div.page-wrapper > div > div.row.layout-main > div > div.layout-main-section > div:nth-child(2) > div > div > div.form-page > div.row.form-section.card-section.visible-section > div > div > form > div:nth-child(5)")
          .style.position = "static"
        document.querySelector("#page-Funnel > div.container.page-body > div.page-wrapper > div > div.row.layout-main > div > div.layout-main-section > div:nth-child(2) > div > div > div.form-page > div.row.form-section.card-section.visible-section > div")
          .style.marginTop = "0"
        document.querySelector("#page-Funnel > div.container.page-body > div.page-wrapper > div > div.row.layout-main > div")
          .style.marginBottom = "0"
        const formColumn = document.querySelector("#page-Funnel > div.container.page-body > div.page-wrapper > div > div.row.layout-main > div > div.layout-main-section > div:nth-child(2) > div > div > div.form-page > div.row.form-section.card-section.visible-section > div > div")
        formColumn.style.position = "static"
        formColumn.style.paddingLeft = "0"
        formColumn.style.paddingRight = "0"
      })
  }
});
