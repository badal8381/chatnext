// Copyright (c) 2025, Hybrowlabs Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on("Notice", {
	refresh(frm) {
		// Add custom buttons
		frm.add_custom_button_actions();
		
		// Show read status summary
		if (!frm.doc.__islocal && frm.doc.status === "Published") {
			frm.show_read_status_summary();
		}
		
		// Auto-mark as read when opened
		if (!frm.doc.__islocal && frm.doc.status === "Published") {
			frm.mark_notice_as_read();
		}
		
		// Show alerts based on priority
		frm.show_priority_alerts();
		
		// Customize form based on status
		frm.customize_form_layout();
	},
	
	onload(frm) {
		// Set default values
		if (frm.doc.__islocal) {
			frm.set_value('is_global', 1);
			frm.set_value('status', 'Draft');
			frm.set_value('priority', 'Medium');
			frm.set_value('notice_type', 'Information');
		}
		
		// Setup field dependencies
		frm.setup_field_dependencies();
	},
	
	is_global(frm) {
		// Show/hide targeting fields based on is_global
		frm.toggle_targeting_fields();
	},
	
	status(frm) {
		// Actions when status changes
		if (frm.doc.status === "Published" && !frm.doc.__islocal) {
			frappe.show_alert({
				message: __("Notice has been published and notifications will be sent"),
				indicator: "green"
			});
		}
	},
	
	priority(frm) {
		// Update styling based on priority
		frm.update_priority_styling();
	},
	
	before_save(frm) {
		// Validate before saving
		if (!frm.doc.is_global) {
			let has_targets = (frm.doc.target_users && frm.doc.target_users.length > 0) ||
							 (frm.doc.target_roles && frm.doc.target_roles.length > 0) ||
							 (frm.doc.target_departments && frm.doc.target_departments.length > 0);
			
			if (!has_targets) {
				frappe.msgprint(__("Please specify target users, roles, or departments for non-global notices"));
				frappe.validated = false;
			}
		}
	}
});

// Extended functions for Notice form
$.extend(frappe.ui.form.Form.prototype, {
	add_custom_button_actions() {
		let frm = this;
		
		if (!frm.doc.__islocal && frm.doc.status === "Published") {
			// Mark as Read button
			frm.add_custom_button(__("Mark as Read"), function() {
				frm.mark_notice_as_read(true);
			}, __("Actions"));
			
			// Acknowledge button (if acknowledgment is required)
			if (frm.doc.allow_acknowledgment) {
				frm.add_custom_button(__("Acknowledge"), function() {
					frm.acknowledge_notice();
				}, __("Actions"));
			}
			
			// View Read Status button (for creators/managers)
			if (frappe.user.has_role(['System Manager', 'HR Manager', 'Administrator'])) {
				frm.add_custom_button(__("View Read Status"), function() {
					frm.show_read_status_report();
				}, __("Reports"));
			}
		}
		
		// Preview button
		if (!frm.doc.__islocal) {
			frm.add_custom_button(__("Preview"), function() {
				frm.preview_notice();
			}, __("View"));
		}
		
		// Duplicate button
		if (!frm.doc.__islocal) {
			frm.add_custom_button(__("Duplicate"), function() {
				frm.duplicate_notice();
			}, __("Actions"));
		}
	},
	
	show_read_status_summary() {
		let frm = this;
		
		frappe.call({
			method: 'get_read_status_summary',
			doc: frm.doc,
			callback: function(r) {
				if (r.message) {
					let stats = r.message;
					let html = `
						<div class="notice-stats" style="background: #f8f9fa; padding: 15px; border-radius: 5px; margin: 10px 0;">
							<h5>📊 Read Status Summary</h5>
							<div class="row">
								<div class="col-md-3">
									<div class="text-center">
										<h4 class="text-primary">${stats.total_users}</h4>
										<small>Total Users</small>
									</div>
								</div>
								<div class="col-md-3">
									<div class="text-center">
										<h4 class="text-success">${stats.read_count}</h4>
										<small>Read (${stats.read_percentage}%)</small>
									</div>
								</div>
								<div class="col-md-3">
									<div class="text-center">
										<h4 class="text-info">${stats.acknowledged_count}</h4>
										<small>Acknowledged (${stats.acknowledged_percentage}%)</small>
									</div>
								</div>
								<div class="col-md-3">
									<div class="text-center">
										<div class="progress" style="height: 20px;">
											<div class="progress-bar bg-success" style="width: ${stats.read_percentage}%"></div>
										</div>
										<small>Progress</small>
									</div>
								</div>
							</div>
						</div>
					`;
					frm.dashboard.add_section(html);
				}
			}
		});
	},
	
	mark_notice_as_read(show_message = false) {
		let frm = this;
		
		frappe.call({
			method: 'mark_as_read',
			doc: frm.doc,
			callback: function(r) {
				if (r.message && show_message) {
					frappe.show_alert({
						message: __("Notice marked as read"),
						indicator: "green"
					});
				}
			}
		});
	},
	
	acknowledge_notice() {
		let frm = this;
		
		frappe.confirm(
			__("Do you want to acknowledge that you have read and understood this notice?"),
			function() {
				frappe.call({
					method: 'mark_as_acknowledged',
					doc: frm.doc,
					callback: function(r) {
						if (r.message) {
							frappe.show_alert({
								message: __("Notice acknowledged successfully"),
								indicator: "green"
							});
							frm.refresh();
						}
					}
				});
			}
		);
	},
	
	show_read_status_report() {
		let frm = this;
		
		frappe.route_options = {
			"notice": frm.doc.name
		};
		frappe.set_route("List", "Notice Read Status");
	},
	
	preview_notice() {
		let frm = this;
		
		let dialog = new frappe.ui.Dialog({
			title: __("Notice Preview"),
			size: "large",
			fields: [
				{
					fieldtype: "HTML",
					fieldname: "preview_html"
				}
			]
		});
		
		let priority_color = {
			"Critical": "danger",
			"High": "warning", 
			"Medium": "info",
			"Low": "secondary"
		};
		
		let html = `
			<div class="notice-preview">
				<div class="alert alert-${priority_color[frm.doc.priority] || 'info'}">
					<h4><i class="fa fa-bell"></i> ${frm.doc.title}</h4>
					<div class="notice-meta">
						<span class="badge badge-${priority_color[frm.doc.priority] || 'info'}">${frm.doc.priority}</span>
						<span class="badge badge-secondary">${frm.doc.notice_type}</span>
						<span class="text-muted">Published: ${frappe.datetime.str_to_user(frm.doc.publish_date)}</span>
					</div>
				</div>
				<div class="notice-content" style="margin: 20px 0;">
					${frm.doc.content || ''}
				</div>
				${frm.doc.expiry_date ? `<div class="text-muted"><small>Expires: ${frappe.datetime.str_to_user(frm.doc.expiry_date)}</small></div>` : ''}
			</div>
		`;
		
		dialog.fields_dict.preview_html.$wrapper.html(html);
		dialog.show();
	},
	
	duplicate_notice() {
		let frm = this;
		
		frappe.confirm(
			__("Create a copy of this notice?"),
			function() {
				frappe.call({
					method: "frappe.client.copy_doc",
					args: {
						dt: "Notice",
						dn: frm.doc.name
					},
					callback: function(r) {
						if (r.message) {
							frappe.set_route("Form", "Notice", r.message.name);
						}
					}
				});
			}
		);
	},
	
	show_priority_alerts() {
		let frm = this;
		
		if (frm.doc.priority === "Critical") {
			frm.dashboard.set_headline_alert(
				__("Critical Priority Notice"),
				"red"
			);
		} else if (frm.doc.priority === "High") {
			frm.dashboard.set_headline_alert(
				__("High Priority Notice"),
				"orange"
			);
		}
	},
	
	customize_form_layout() {
		let frm = this;
		
		// Add custom CSS for different priorities
		if (frm.doc.priority === "Critical") {
			frm.page.page.find('.page-head').addClass('bg-danger text-white');
		} else if (frm.doc.priority === "High") {
			frm.page.page.find('.page-head').addClass('bg-warning');
		}
		
		// Disable editing if expired
		if (frm.doc.status === "Expired") {
			frm.disable_form();
			frm.set_intro(__("This notice has expired"), "yellow");
		}
	},
	
	setup_field_dependencies() {
		let frm = this;
		
		// Setup targeting field dependencies
		frm.toggle_targeting_fields();
		
		// Setup date field validations
		frm.set_query("expiry_date", function() {
			return {
				query: "frappe.desk.queries.get_filtered_datetime",
				filters: {
					"from_date": frm.doc.publish_date
				}
			};
		});
	},
	
	toggle_targeting_fields() {
		let frm = this;
		
		let show_targeting = !frm.doc.is_global;
		
		frm.toggle_display(['target_users', 'target_roles', 'target_departments'], show_targeting);
		frm.toggle_reqd(['target_users', 'target_roles', 'target_departments'], false);
	},
	
	update_priority_styling() {
		let frm = this;
		
		// Remove existing priority classes
		frm.page.page.find('.page-head').removeClass('bg-danger bg-warning bg-info text-white');
		
		// Add new priority styling
		if (frm.doc.priority === "Critical") {
			frm.page.page.find('.page-head').addClass('bg-danger text-white');
		} else if (frm.doc.priority === "High") {
			frm.page.page.find('.page-head').addClass('bg-warning');
		} else if (frm.doc.priority === "Medium") {
			frm.page.page.find('.page-head').addClass('bg-info text-white');
		}
	}
});

// Auto-refresh notices list view every 5 minutes
frappe.listview_settings['Notice'] = {
	refresh: function(listview) {
		// Auto-refresh every 5 minutes
		if (!listview.auto_refresh_set) {
			setInterval(function() {
				if (frappe.get_route_str() === "List/Notice") {
					listview.refresh();
				}
			}, 300000); // 5 minutes
			listview.auto_refresh_set = true;
		}
	},
	
	get_indicator: function(doc) {
		// Status indicators
		if (doc.status === "Published") {
			if (doc.priority === "Critical") {
				return [__("Published"), "red", "status,=,Published"];
			} else if (doc.priority === "High") {
				return [__("Published"), "orange", "status,=,Published"];
			} else {
				return [__("Published"), "green", "status,=,Published"];
			}
		} else if (doc.status === "Draft") {
			return [__("Draft"), "grey", "status,=,Draft"];
		} else if (doc.status === "Expired") {
			return [__("Expired"), "darkgrey", "status,=,Expired"];
		} else if (doc.status === "Archived") {
			return [__("Archived"), "blue", "status,=,Archived"];
		}
	},
	
	onload: function(listview) {
		// Add quick filters
		listview.page.add_menu_item(__("My Notices"), function() {
			frappe.route_options = {
				"target_users": frappe.session.user
			};
			frappe.set_route("List", "Notice");
		});
		
		listview.page.add_menu_item(__("Published Notices"), function() {
			frappe.route_options = {
				"status": "Published"
			};
			frappe.set_route("List", "Notice");
		});
		
		listview.page.add_menu_item(__("Critical Notices"), function() {
			frappe.route_options = {
				"priority": "Critical",
				"status": "Published"
			};
			frappe.set_route("List", "Notice");
		});
	}
};

// Custom function to show user notices in a widget
window.show_user_notices = function() {
	frappe.call({
		method: "nextai.nextai.doctype.notice.notice.get_user_notices",
		callback: function(r) {
			if (r.message && r.message.length > 0) {
				let notices = r.message;
				let html = '<div class="user-notices">';
				
				notices.forEach(function(notice) {
					let priority_class = {
						"Critical": "alert-danger",
						"High": "alert-warning",
						"Medium": "alert-info",
						"Low": "alert-secondary"
					};
					
					let read_status = notice.read_at ? 'Read' : 'Unread';
					let ack_status = notice.acknowledged_at ? 'Acknowledged' : 'Not Acknowledged';
					
					html += `
						<div class="alert ${priority_class[notice.priority] || 'alert-info'} notice-item" 
							 data-notice="${notice.name}" style="cursor: pointer; margin-bottom: 10px;">
							<h6><i class="fa fa-bell"></i> ${notice.title}</h6>
							<p>${notice.content.substring(0, 150)}${notice.content.length > 150 ? '...' : ''}</p>
							<div class="notice-meta">
								<span class="badge badge-secondary">${notice.notice_type}</span>
								<span class="badge badge-${notice.read_at ? 'success' : 'warning'}">${read_status}</span>
								${notice.allow_acknowledgment ? 
									`<span class="badge badge-${notice.acknowledged_at ? 'success' : 'danger'}">${ack_status}</span>` : 
									''}
								<span class="text-muted">${frappe.datetime.str_to_user(notice.publish_date)}</span>
							</div>
						</div>
					`;
				});
				
				html += '</div>';
				
				let dialog = new frappe.ui.Dialog({
					title: __("Your Notices"),
					size: "large",
					fields: [
						{
							fieldtype: "HTML",
							fieldname: "notices_html"
						}
					]
				});
				
				dialog.fields_dict.notices_html.$wrapper.html(html);
				
				// Add click handlers
				dialog.fields_dict.notices_html.$wrapper.find('.notice-item').click(function() {
					let notice_name = $(this).data('notice');
					frappe.set_route('Form', 'Notice', notice_name);
					dialog.hide();
				});
				
				dialog.show();
			} else {
				frappe.msgprint(__("No new notices for you"));
			}
		}
	});
};

// Notice Popup System
frappe.notice_popup_manager = {
	shown_notices: new Set(),
	
	init: function() {
		// Check for popup notices when the system loads
		this.check_popup_notices();
		
		// Check every 5 minutes for new popup notices
		setInterval(() => {
			this.check_popup_notices();
		}, 300000); // 5 minutes
	},
	
	check_popup_notices: function() {
		frappe.call({
			method: "nextai.nextai.doctype.notice.notice.get_popup_notices",
			callback: (r) => {
				if (r.message && r.message.length > 0) {
					r.message.forEach(notice => {
						if (!this.shown_notices.has(notice.name)) {
							this.show_popup_notice(notice);
							this.shown_notices.add(notice.name);
						}
					});
				}
			}
		});
	},
	
	show_popup_notice: function(notice) {
		let priority_color = {
			"Critical": "danger",
			"High": "warning", 
			"Medium": "info",
			"Low": "secondary"
		};
		
		let dialog = new frappe.ui.Dialog({
			title: `<i class="fa fa-bell"></i> ${notice.title}`,
			size: "large",
			fields: [
				{
					fieldtype: "HTML",
					fieldname: "notice_content",
					options: `
						<div class="notice-popup">
							<div class="alert alert-${priority_color[notice.priority] || 'info'}" style="margin-bottom: 20px;">
								<div class="notice-header" style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
									<div>
										<span class="badge badge-${priority_color[notice.priority] || 'info'} mr-2">${notice.priority}</span>
										<span class="badge badge-secondary mr-2">${notice.notice_type}</span>
										<small class="text-muted">Published: ${frappe.datetime.str_to_user(notice.publish_date)}</small>
									</div>
								</div>
							</div>
							<div class="notice-body" style="margin: 20px 0; max-height: 400px; overflow-y: auto;">
								${notice.content}
							</div>
							${notice.expiry_date ? `<div class="text-muted"><small><i class="fa fa-clock-o"></i> Expires: ${frappe.datetime.str_to_user(notice.expiry_date)}</small></div>` : ''}
						</div>
					`
				}
			],
			primary_action_label: notice.allow_acknowledgment ? __("Acknowledge & Close") : __("Mark as Read"),
			primary_action: () => {
				this.handle_popup_action(notice, dialog);
			},
			secondary_action_label: __("View Full Notice"),
			secondary_action: () => {
				frappe.set_route('Form', 'Notice', notice.name);
				dialog.hide();
			}
		});
		
		// Auto-mark as read when popup is shown
		frappe.call({
			method: "nextai.nextai.doctype.notice.notice.mark_notice_as_read",
			args: {
				notice_name: notice.name
			}
		});
		
		// Add custom styling for priority
		if (notice.priority === "Critical") {
			dialog.$wrapper.find('.modal-header').addClass('bg-danger text-white');
		} else if (notice.priority === "High") {
			dialog.$wrapper.find('.modal-header').addClass('bg-warning');
		}
		
		dialog.show();
		
		// Focus on primary action for keyboard users
		setTimeout(() => {
			dialog.$wrapper.find('.btn-primary').focus();
		}, 500);
	},
	
	handle_popup_action: function(notice, dialog) {
		if (notice.allow_acknowledgment) {
			frappe.call({
				method: "nextai.nextai.doctype.notice.notice.mark_notice_as_acknowledged",
				args: {
					notice_name: notice.name
				},
				callback: (r) => {
					if (r.message) {
						frappe.show_alert({
							message: __("Notice acknowledged successfully"),
							indicator: "green"
						});
					}
				}
			});
		}
		dialog.hide();
	},
	
	reset_shown_notices: function() {
		// Reset the shown notices (useful for testing or admin functions)
		this.shown_notices.clear();
	}
};

// Initialize popup manager when document is ready
$(document).ready(function() {
	// Wait for frappe to be fully loaded
	frappe.ready(() => {
		if (frappe.session.user !== "Guest") {
			frappe.notice_popup_manager.init();
		}
	});
});

// Global function to manually check for popup notices (for testing)
window.check_notice_popups = function() {
	frappe.notice_popup_manager.check_popup_notices();
};

// Global function to reset shown notices (for testing)
window.reset_notice_popups = function() {
	frappe.notice_popup_manager.reset_shown_notices();
	frappe.show_alert({
		message: __("Notice popup history reset"),
		indicator: "blue"
	});
};
