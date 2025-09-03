frappe.query_reports["Detailed Submitted Forms Report"] = {
  onload(report) {
    const trigger = frappe.utils.debounce(() => report.refresh(), 250);

    // ensure Dynamic Link gets the selected doctype
    const refDocFilter = report.get_filter("reference_docname");
    if (refDocFilter && !refDocFilter._wired) {
      refDocFilter.get_query = () => {
        const dt = report.get_filter_value("reference_doctype");
        // if no doctype selected, return empty to avoid broken queries
        return dt ? { doctype: dt } : {};
      };
      refDocFilter._wired = true;
    }

    // when DocType changes: clear DocName (it belongs to previous doctype)
    const onDocTypeChange = () => {
      report.set_filter_value("reference_docname", "");
      trigger();
    };
    const dtFilter = report.get_filter("reference_doctype");
    if (dtFilter && !dtFilter._wired) {
      dtFilter.df.onchange = onDocTypeChange;
      dtFilter._wired = true;
    }

    // apply on change
    ["reference_docname","reference_form","submitted_by","submitted_at_from","submitted_at_to"]
      .forEach(f => {
        const ff = report.get_filter(f);
        if (ff && !ff._oc) { ff.df.onchange = trigger; ff._oc = true; }
      });
  },

  filters: [
    { fieldname: "reference_doctype", label: "Reference DocType", fieldtype: "Link", options: "DocType" },
    { fieldname: "reference_docname", label: "Reference DocName", fieldtype: "Dynamic Link", options: "reference_doctype" },
    { fieldname: "reference_form", label: "Reference Form", fieldtype: "Link", options: "Microapp Form Widget" },
    { fieldname: "submitted_by", label: "Submitted By", fieldtype: "Link", options: "User" },
    { fieldname: "submitted_at_from", label: "From Date", fieldtype: "Date" },
    { fieldname: "submitted_at_to", label: "To Date", fieldtype: "Date" },
  ],
};
