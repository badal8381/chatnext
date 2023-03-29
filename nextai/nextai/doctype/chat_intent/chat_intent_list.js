
frappe.listview_settings['Chat Intent'] = {
	onload(listview) {
		let d = new frappe.ui.Dialog({
			title: "Enter Prompt",
			fields: [
				{
					label: "Prompt",
					fieldname: 'prompt',
					fieldtype: 'Data'
				}
			],
			primary_action_label: 'Submit',
			primary_action(values) {
				frappe.call({
				method: "nextai.nextai.doctype.chat_intent.chat_intent.create_chat_intent",
				args: {
				  ...values
				},
				callback: function(response) {
				  // handle the response from the server
				  var result = response.message;
				  console.log(result);
				}
			  });
				d.hide();
			}
		},
		)
		// triggers once before the list is loaded
		listview.page.set_secondary_action('Generate', () => {
			d.show()
			
		})
	},
}
