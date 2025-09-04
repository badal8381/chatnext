// Copyright (c) 2025, Hybrowlabs Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on("CN Microapp Definition", {
	onload(frm) {
		if (frm.doc.menu_options && frm.doc.menu_options.length === 0) {
			populate_menu_options(frm);
		}
	},
	refresh(frm) {
		if (!frm.doc.__islocal) {
			frm.add_custom_button(__('Repopulate Menu Options'), function() {
				populate_menu_options(frm);
			});
		}
	},
});

function populate_menu_options(frm) {
	frappe.call({
		method: 'frappe.client.get_list',
		args: {
			doctype: 'Menu Options',
			fields: ['name', 'route'],
			limit: 0
		},
		callback: function(r) {
			if (r.message && r.message.length > 0) {
				// Clear existing rows
				frm.clear_table('menu_options');
				
				// Add all menu options to the child table
				r.message.forEach(function(menu_option) {
					let child_row = frm.add_child('menu_options');
					child_row.enabled = 1; // Enable by default
					child_row.route_name = menu_option.name;
					child_row.route = menu_option.route;
				});
				
				frm.refresh_field('menu_options');
				frappe.msgprint(__('Successfully populated {0} menu options', [r.message.length]));
			} else {
				frappe.msgprint(__('No Menu Options found to populate'));
			}
		},
		error: function(r) {
			frappe.msgprint(__('Error fetching Menu Options: {0}', [r.message || 'Unknown error']));
		}
	});
}
