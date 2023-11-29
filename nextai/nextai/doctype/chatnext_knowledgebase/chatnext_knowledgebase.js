// Copyright (c) 2023, Hybrowlabs Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('ChatNext Knowledgebase', {
	refresh: function(frm) {
		frm.add_custom_button(__('Embed Data'), function(){
			frappe.call({
                method: "nextai.nextai.doctype.ai_knowledgebase.ai_knowledgebase.embed_data",
                args: {
                    doc: frm.doc.name
                },
                callback: function(response) {
                    if (response.message){
						frappe.msgprint("Successfully Scheduled the data to be Embedded!")
					}
					else{
						frappe.msgprint("Something went wrong!")
					}
                }
            });

		});
		frm.add_custom_button(__('Import Sitemap'), function(){
			let d = new frappe.ui.Dialog({
				title: 'Import Sitemap',
				fields: [
					{
						label: 'URL',
						fieldname: 'url',
						fieldtype: 'Data'
					}
				],
				size: 'large',
				primary_action_label: 'Import',
				primary_action(values) {
					frappe.call({
						method: "nextai.nextai.doctype.ai_knowledgebase.ai_knowledgebase.import_sitemap",
						args: {
							doc: frm.doc.name,
							xml: values.url
						},
						callback: function(response) {
							if (response.message == 1){
								frappe.msgprint("Successfully Imported Sitemap!")
								location.reload();
							}
							else{
								frappe.msgprint("Something went wrong!")
							}
						}
					});
					d.hide();
				}
			});
			
			d.show();
		
			

		});

	}
});
