frappe.views.ListView = class ListView extends frappe.views.ListView {
  get_actions_menu_items() {
    var actions_menu_items = super.get_actions_menu_items(),
      bulk_unassignment = function () {
        return {
          label: __("Add to funnel", null, "Button in list view actions menu"),
          action: function () {
            const selected_contacts = cur_list?.get_checked_items(true) || [];
            const doctype = cur_list?.doctype || "";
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
          },
          standard: true,
        };
      };
    actions_menu_items.splice(0, 0, bulk_unassignment());

    return actions_menu_items;
  }
};
