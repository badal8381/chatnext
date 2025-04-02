$.extend(frappe.model, {
  all_fieldtypes: [
		...frappe.model.all_fieldtypes,
    "Dynamic Form",
    "Form Builder",
	],
})