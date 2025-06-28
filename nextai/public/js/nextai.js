// NextAI Module - Global JavaScript

// Initialize Notice Popup System when Frappe desk loads
$(document).ready(function() {
	// Wait for frappe to be available and user to be logged in
	function initializeNoticeSystem() {
		if (typeof frappe !== 'undefined' && frappe.session && frappe.session.user && frappe.session.user !== "Guest") {
			// Check if Notice module is available before initializing
			frappe.call({
				method: "frappe.client.get_list",
				args: {
					doctype: "DocType",
					filters: {"name": "Notice"},
					limit: 1
				},
				callback: function(r) {
					if (r.message && r.message.length > 0) {
						// Notice module is available, initialize popup manager
						if (frappe.notice_popup_manager) {
							frappe.notice_popup_manager.init();
						}
						
						// Add notice bell icon to navbar if not exists
						setTimeout(function() {
							add_notice_bell_to_navbar();
						}, 1000);
					}
				},
				error: function() {
					// Silently handle errors - Notice module may not be available
				}
			});
		} else {
			// Retry after 1 second if frappe isn't ready yet
			setTimeout(initializeNoticeSystem, 1000);
		}
	}
	
	// Start initialization
	setTimeout(initializeNoticeSystem, 500);
});

// Add notice bell icon to navbar
function add_notice_bell_to_navbar() {
	// Check if navbar exists and notice bell isn't already added
	if (!$('.navbar-nav.ml-auto').length || $('.navbar .notice-bell').length > 0) {
		return; // Navbar not found or already added
	}
	
	// Add notice bell to navbar
	let notice_bell = `
		<li class="nav-item dropdown notice-bell">
			<a class="nav-link" href="#" onclick="window.show_user_notices(); return false;" 
			   title="View Your Notices" style="color: #666;">
				<i class="fa fa-bell" style="font-size: 16px;"></i>
				<span class="badge badge-danger notice-count" style="display: none; position: absolute; top: 5px; right: 8px; font-size: 10px; padding: 2px 5px;"></span>
			</a>
		</li>
	`;
	
	// Add to navbar
	$('.navbar-nav.ml-auto').prepend(notice_bell);
	
	// Update notice count
	update_notice_count();
	
	// Update count every 2 minutes
	setInterval(update_notice_count, 120000);
}

// Update unread notice count in navbar
function update_notice_count() {
	// Safety check - only run if notice bell exists
	if (!$('.notice-bell').length) {
		return;
	}
	
	frappe.call({
		method: "nextai.nextai.doctype.notice.notice.get_unread_notice_count",
		callback: function(r) {
			if (r.message && r.message > 0) {
				$('.notice-count').text(r.message).show();
				$('.notice-bell .fa-bell').addClass('text-warning');
			} else {
				$('.notice-count').hide();
				$('.notice-bell .fa-bell').removeClass('text-warning');
			}
		},
		error: function() {
			// Silently handle errors to avoid console spam
		}
	});
}

// Enhanced notice popup manager - only initialize if frappe is available
if (typeof frappe !== 'undefined') {
	frappe.notice_popup_manager = {
		shown_notices: new Set(),
		check_interval: null,
		initialized: false,
		
		init: function() {
			if (this.initialized) {
				return; // Already initialized
			}
			
			this.initialized = true;
			
			// Check for popup notices when the system loads
			setTimeout(() => {
				this.check_popup_notices();
			}, 2000); // Wait 2 seconds for everything to load
			
			// Check every 5 minutes for new popup notices
			this.check_interval = setInterval(() => {
				this.check_popup_notices();
			}, 300000); // 5 minutes
		},
		
		check_popup_notices: function() {
			// Safety check
			if (!frappe.session.user || frappe.session.user === "Guest") {
				return;
			}
			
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
				},
				error: function() {
					// Silently handle errors to avoid console spam
				}
			});
		},
		
		show_popup_notice: function(notice) {
			// Safety check - ensure frappe UI is available
			if (!frappe.ui || !frappe.ui.Dialog) {
				return;
			}
			
			let priority_color = {
				"Critical": "danger",
				"High": "warning", 
				"Medium": "info",
				"Low": "secondary"
			};
			
			let dialog = new frappe.ui.Dialog({
				title: `<i class="fa fa-bell"></i> ${notice.title}`,
				size: "large",
				modalClass: "notice-popup-modal",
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
				},
				error: function() {
					// Silently handle errors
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
				if (dialog.$wrapper.find('.btn-primary').length) {
					dialog.$wrapper.find('.btn-primary').focus();
				}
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
					},
					error: function() {
						// Silently handle errors
					}
				});
			}
			dialog.hide();
		},
		
		reset_shown_notices: function() {
			// Reset the shown notices (useful for testing or admin functions)
			this.shown_notices.clear();
		},
		
		destroy: function() {
			if (this.check_interval) {
				clearInterval(this.check_interval);
				this.check_interval = null;
			}
			this.initialized = false;
		}
	};
}

// Global helper functions - only define if not already defined
if (!window.check_notice_popups) {
	window.check_notice_popups = function() {
		if (frappe.notice_popup_manager) {
			frappe.notice_popup_manager.check_popup_notices();
		}
	};
}

if (!window.reset_notice_popups) {
	window.reset_notice_popups = function() {
		if (frappe.notice_popup_manager) {
			frappe.notice_popup_manager.reset_shown_notices();
			frappe.show_alert({
				message: __("Notice popup history reset"),
				indicator: "blue"
			});
		}
	};
}

// Show user notices widget - only define if not already defined
if (!window.show_user_notices) {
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
		},
		error: function() {
			frappe.msgprint(__("Could not fetch notices"));
		}
	});
	};
} 