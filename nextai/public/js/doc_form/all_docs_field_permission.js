const addCustomFieldPermission = (doctype) => {
    frappe.ui.form.on(doctype, {
        onload: function (frm) {
            frappe.call({
                method: "nextai.api.doctype_meta.get_fields",
                args: {
                    doctype: frm.doctype,
                    docname: frm.docname,
                    field_name_only: false,
                    include_breaks: true,
                    all_fields: false,
                    detailed: false,
                },
                callback: function (r) {
                    if (!r.message) return;
                    if (!frm.fields_dict) return;
                    let fieldDefs = r.message;
                    let fieldMap = {};
                    fieldDefs.forEach(fd => {
                        fieldMap[fd.fieldname] = fd;
                    });
                    Object.keys(frm.fields_dict).forEach(fieldname => {
                        const df = frm.fields_dict[fieldname].df
                        if (df.fieldtype?.endsWith(" Break")) return;
                        // if (df.fieldtype?.indexOf("Table") > -1) return;
                        if (!fieldMap[fieldname]) {
                            frm.set_df_property(fieldname, 'hidden', 1);
                            frm.set_df_property(fieldname, 'reqd', 0);
                            return;
                        }
                        if (fieldMap[fieldname].read_only) {
                            frm.set_df_property(fieldname, 'read_only', 1);
                        } else {
                            frm.set_df_property(fieldname, 'permlevel', 0);
                        }
                    });

                    frm.refresh_fields();
                }
            });
        }
    });
}

frappe.call({
    method:
        'nextai.api.permission.manager.get_managed_doctype_list',
    callback: function (r) {
        if (r.message) {
            console.log(r)
            r.message.forEach(function (doctype_name) {
                addCustomFieldPermission(doctype_name)
            })
        }
    },
})
