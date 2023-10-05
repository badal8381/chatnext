frappe.listview_settings["Lead"] = {
  onload: function (list_view) {
    list_view.page.add_action_item("Add to funnel", function () {
      const selected_contacts = list_view.get_checked_items(true);
      const doctype = list_view?.doctype || "";
      frappe.call({
        method:
          "nextai.funnel.doctype.funnel_task.utils.get_custom_trigger_funnels",
        args: {
          doctype: doctype,
        },
        callback: function (response) {
          const options =
            response?.message?.map((item) => ({
              label: item?.parent || "",
              value: item?.name || "",
            })) || [];

          let d = new frappe.ui.Dialog({
            title: "Select a Funnel",
            fields: [
              {
                fieldtype: "Select",
                label: "Funnel Name",
                fieldname: "funnel_name",
                reqd: true,
                options: options,
              },
            ],
            size: "small",
            primary_action_label: "Submit",
            primary_action(values) {
              selected_contacts.forEach((doc) => {
                frappe.call({
                  method:
                    "nextai.funnel.doctype.funnel_task.triggers.on_custom_trigger.trigger",
                  args: {
                    trigger_name: values.funnel_name,
                    doctype: doctype,
                    doctype_name: doc,
                  },
                });
              });
              d.hide();
            },
          });

          d.show();
        },
      });
    });
  },
};
