// Copyright (c) 2025, Hybrowlabs Technologies and contributors
// For license information, please see license.txt

// Notice List View Customizations
frappe.listview_settings['Notice'] = {
	add_fields: ["status", "priority", "notice_type", "is_global", "publish_date", "expiry_date"],
	
	onload: function(listview) {
		// Add custom buttons to the list view
		listview.page.add_menu_item(__("My Notices"), function() {
			show_user_notices_dialog();
		});
		
		listview.page.add_menu_item(__("Notice Statistics"), function() {
			show_notice_statistics();
		});
		
		// Add bulk actions
		if (frappe.user.has_role(['System Manager', 'HR Manager', 'Administrator'])) {
			listview.page.add_actions_menu_item(__("Bulk Publish"), function() {
				bulk_publish_notices(listview);
			});
			
			listview.page.add_actions_menu_item(__("Bulk Archive"), function() {
				bulk_archive_notices(listview);
			});
		}
	},
	
	refresh: function(listview) {
		// Auto-refresh list every 5 minutes if on notices page
		if (!listview.auto_refresh_interval) {
			listview.auto_refresh_interval = setInterval(function() {
				if (frappe.get_route_str() === "List/Notice") {
					listview.refresh();
				}
			}, 300000); // 5 minutes
		}
	},
	
	get_indicator: function(doc) {
		// Custom indicators based on status and priority
		if (doc.status === "Published") {
			if (doc.priority === "Critical") {
				return [__("Critical"), "red", "status,=,Published|priority,=,Critical"];
			} else if (doc.priority === "High") {
				return [__("High Priority"), "orange", "status,=,Published|priority,=,High"];
			} else {
				return [__("Published"), "green", "status,=,Published"];
			}
		} else if (doc.status === "Draft") {
			return [__("Draft"), "grey", "status,=,Draft"];
		} else if (doc.status === "Expired") {
			return [__("Expired"), "red", "status,=,Expired"];
		} else if (doc.status === "Archived") {
			return [__("Archived"), "blue", "status,=,Archived"];
		}
	},
	
	formatters: {
		title: function(value, field, doc) {
			// Add priority icons to titles
			let icon = "";
			if (doc.priority === "Critical") {
				icon = '<i class="fa fa-exclamation-triangle text-danger"></i> ';
			} else if (doc.priority === "High") {
				icon = '<i class="fa fa-exclamation-circle text-warning"></i> ';
			}
			return icon + value;
		}
	},
	
	after_render: function(listview) {
		// Add custom CSS for different priorities
		listview.$result.find('.list-row').each(function() {
			let $row = $(this);
			let doc_name = $row.attr('data-name');
			if (doc_name) {
				let doc = listview.data.find(d => d.name === doc_name);
				if (doc) {
					if (doc.priority === "Critical") {
						$row.addClass('critical-notice');
					} else if (doc.priority === "High") {
						$row.addClass('high-priority-notice');
					}
				}
			}
		});
	}
};

// Helper functions
function show_user_notices_dialog() {
	frappe.call({
		method: "nextai.nextai.doctype.notice.notice.get_user_notices",
		args: {
			limit: 20
		},
		callback: function(r) {
			if (r.message && r.message.length > 0) {
				let notices = r.message;
				display_notices_dialog(notices);
			} else {
				frappe.msgprint(__("No notices found for you"));
			}
		}
	});
}

function display_notices_dialog(notices) {
	let html = '<div class="user-notices-list">';
	
	notices.forEach(function(notice) {
		let priority_class = {
			"Critical": "alert-danger",
			"High": "alert-warning",
			"Medium": "alert-info",
			"Low": "alert-light"
		}[notice.priority] || "alert-info";
		
		let read_status = notice.read_at ? 
			'<span class="badge badge-success">Read</span>' : 
			'<span class="badge badge-warning">Unread</span>';
		
		let ack_status = notice.allow_acknowledgment ? 
			(notice.acknowledged_at ? 
				'<span class="badge badge-success">Acknowledged</span>' : 
				'<span class="badge badge-danger">Not Acknowledged</span>') : '';
		
		html += `
			<div class="alert ${priority_class} notice-card" data-notice="${notice.name}" 
				 style="cursor: pointer; margin-bottom: 15px; border-left: 4px solid;">
				<div class="d-flex justify-content-between align-items-start">
					<div class="flex-grow-1">
						<h6 class="alert-heading mb-1">
							<i class="fa fa-bell"></i> ${notice.title}
						</h6>
						<p class="mb-2">${notice.content.substring(0, 200)}${notice.content.length > 200 ? '...' : ''}</p>
						<div class="notice-meta">
							<span class="badge badge-secondary">${notice.notice_type}</span>
							<span class="badge badge-primary">${notice.priority}</span>
							${read_status}
							${ack_status}
							<small class="text-muted ml-2">
								${frappe.datetime.str_to_user(notice.publish_date)}
							</small>
						</div>
					</div>
				</div>
			</div>
		`;
	});
	
	html += '</div>';
	
	let dialog = new frappe.ui.Dialog({
		title: __("Your Notices"),
		size: "extra-large",
		fields: [
			{
				fieldtype: "HTML",
				fieldname: "notices_html"
			}
		],
		primary_action_label: __("Refresh"),
		primary_action: function() {
			show_user_notices_dialog();
			dialog.hide();
		}
	});
	
	dialog.fields_dict.notices_html.$wrapper.html(html);
	
	// Add click handlers
	dialog.fields_dict.notices_html.$wrapper.find('.notice-card').click(function() {
		let notice_name = $(this).data('notice');
		frappe.set_route('Form', 'Notice', notice_name);
		dialog.hide();
	});
	
	dialog.show();
}

function show_notice_statistics() {
	frappe.call({
		method: "nextai.nextai.doctype.notice.notice.get_notice_stats",
		callback: function(r) {
			if (r.message) {
				let stats = r.message;
				display_statistics_dialog(stats);
			}
		}
	});
}

function display_statistics_dialog(stats) {
	let html = `
		<div class="notice-statistics">
			<div class="row">
				<div class="col-md-6">
					<div class="card">
						<div class="card-header">
							<h5><i class="fa fa-bar-chart"></i> Notice Statistics</h5>
						</div>
						<div class="card-body">
							<div class="text-center mb-3">
								<h3 class="text-primary">${stats.active_count}</h3>
								<small>Active Notices</small>
							</div>
							<div class="text-center mb-3">
								<h3 class="text-warning">${stats.expiring_soon}</h3>
								<small>Expiring in 7 Days</small>
							</div>
						</div>
					</div>
				</div>
				<div class="col-md-6">
					<div class="card">
						<div class="card-header">
							<h5><i class="fa fa-pie-chart"></i> By Status</h5>
						</div>
						<div class="card-body">
	`;
	
	if (stats.by_status && stats.by_status.length > 0) {
		stats.by_status.forEach(function(item) {
			let color = {
				"Published": "success",
				"Draft": "secondary", 
				"Expired": "danger",
				"Archived": "info"
			}[item.status] || "primary";
			
			html += `
				<div class="d-flex justify-content-between align-items-center mb-2">
					<span>${item.status}</span>
					<span class="badge badge-${color}">${item.count}</span>
				</div>
			`;
		});
	}
	
	html += `
						</div>
					</div>
				</div>
			</div>
		</div>
	`;
	
	let dialog = new frappe.ui.Dialog({
		title: __("Notice Statistics"),
		size: "large",
		fields: [
			{
				fieldtype: "HTML",
				fieldname: "stats_html"
			}
		]
	});
	
	dialog.fields_dict.stats_html.$wrapper.html(html);
	dialog.show();
}

function bulk_publish_notices(listview) {
	let selected = listview.get_checked_items();
	if (!selected.length) {
		frappe.msgprint(__("Please select notices to publish"));
		return;
	}
	
	frappe.confirm(
		__("Publish {0} selected notice(s)?", [selected.length]),
		function() {
			frappe.call({
				method: "frappe.client.bulk_update",
				args: {
					docs: selected.map(d => ({
						doctype: "Notice",
						name: d.name,
						status: "Published"
					}))
				},
				callback: function(r) {
					if (!r.exc) {
						frappe.show_alert({
							message: __("Notices published successfully"),
							indicator: "green"
						});
						listview.refresh();
					}
				}
			});
		}
	);
}

function bulk_archive_notices(listview) {
	let selected = listview.get_checked_items();
	if (!selected.length) {
		frappe.msgprint(__("Please select notices to archive"));
		return;
	}
	
	frappe.confirm(
		__("Archive {0} selected notice(s)?", [selected.length]),
		function() {
			frappe.call({
				method: "frappe.client.bulk_update",
				args: {
					docs: selected.map(d => ({
						doctype: "Notice",
						name: d.name,
						status: "Archived"
					}))
				},
				callback: function(r) {
					if (!r.exc) {
						frappe.show_alert({
							message: __("Notices archived successfully"),
							indicator: "green"
						});
						listview.refresh();
					}
				}
			});
		}
	);
}

// Add custom CSS for notice priorities
$(document).ready(function() {
	if (!$('#notice-priority-styles').length) {
		$('head').append(`
			<style id="notice-priority-styles">
				.critical-notice {
					border-left: 4px solid #dc3545 !important;
					background-color: #f8d7da !important;
				}
				.high-priority-notice {
					border-left: 4px solid #ffc107 !important;
					background-color: #fff3cd !important;
				}
				.notice-card {
					transition: all 0.3s ease;
				}
				.notice-card:hover {
					transform: translateY(-2px);
					box-shadow: 0 4px 8px rgba(0,0,0,0.1);
				}
			</style>
		`);
	}
}); 