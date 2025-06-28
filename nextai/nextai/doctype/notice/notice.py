# Copyright (c) 2025, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe import _
from datetime import datetime, date
from frappe.utils import nowdate, get_datetime, add_days


class Notice(Document):
	def validate(self):
		"""Validate Notice before saving"""
		self.validate_dates()
		self.validate_targeting()
		self.set_status()
	
	def before_save(self):
		"""Actions before saving the document"""
		# Set publish date if not set
		if not self.publish_date:
			self.publish_date = nowdate()
	
	def after_insert(self):
		"""Actions after inserting a new notice"""
		if self.status == "Published":
			self.notify_users()
	
	def on_update(self):
		"""Actions when notice is updated"""
		# If status changed to Published, notify users
		if self.has_value_changed("status") and self.status == "Published":
			self.notify_users()
	
	def validate_dates(self):
		"""Validate publish and expiry dates"""
		if self.expiry_date and self.publish_date:
			if get_datetime(self.expiry_date) < get_datetime(self.publish_date):
				frappe.throw(_("Expiry Date cannot be before Publish Date"))
	
	def validate_targeting(self):
		"""Validate targeting configuration"""
		if not self.is_global:
			has_targets = (
				(self.target_users and len(self.target_users) > 0) or
				(self.target_roles and len(self.target_roles) > 0) or
				(self.target_departments and len(self.target_departments) > 0)
			)
			if not has_targets:
				frappe.throw(_("Please specify target users, roles, or departments for non-global notices"))
	
	def set_status(self):
		"""Auto-set status based on dates and current status"""
		today = get_datetime(nowdate())
		publish_date = get_datetime(self.publish_date) if self.publish_date else None
		expiry_date = get_datetime(self.expiry_date) if self.expiry_date else None
		
		# Auto-expire if past expiry date
		if expiry_date and today > expiry_date and self.status == "Published":
			self.status = "Expired"
		
		# Auto-publish if publish date is today or past and status is Draft
		elif publish_date and today >= publish_date and self.status == "Draft":
			self.status = "Published"
	
	def notify_users(self):
		"""Send notifications to target users"""
		if self.status != "Published":
			return
		
		target_users = self.get_target_users()
		
		for user in target_users:
			# Create read status record
			self.create_read_status(user)
			
			# Send email notification if enabled
			if self.send_email:
				self.send_email_notification(user)
	
	def get_target_users(self):
		"""Get list of users who should receive this notice"""
		users = set()
		
		if self.is_global:
			# Get all active users
			all_users = frappe.get_all("User", 
				filters={"enabled": 1, "user_type": "System User"},
				pluck="name"
			)
			users.update(all_users)
		else:
			# Add specific users
			if self.target_users:
				for row in self.target_users:
					users.add(row.user)
			
			# Add users from target roles
			if self.target_roles:
				for row in self.target_roles:
					role_users = frappe.get_all("Has Role",
						filters={"role": row.role, "parenttype": "User"},
						pluck="parent"
					)
					users.update(role_users)
			
			# Add users from target departments
			if self.target_departments:
				for row in self.target_departments:
					dept_users = frappe.get_all("Employee",
						filters={"department": row.department, "status": "Active"},
						pluck="user_id"
					)
					# Filter out None values
					dept_users = [user for user in dept_users if user]
					users.update(dept_users)
		
		# Remove Administrator and Guest users
		users.discard("Administrator")
		users.discard("Guest")
		
		return list(users)
	
	def create_read_status(self, user):
		"""Create read status record for user"""
		# Check if read status already exists
		exists = frappe.db.exists("Notice Read Status", {
			"notice": self.name,
			"user": user
		})
		
		if not exists:
			read_status = frappe.get_doc({
				"doctype": "Notice Read Status",
				"notice": self.name,
				"user": user,
				"read_at": None  # Will be set when user actually reads
			})
			read_status.insert(ignore_permissions=True)
	
	def send_email_notification(self, user):
		"""Send email notification to user"""
		try:
			user_doc = frappe.get_doc("User", user)
			if not user_doc.email:
				return
			
			subject = f"New Notice: {self.title}"
			
			# Create email content
			message = f"""
			<div style="font-family: Arial, sans-serif; max-width: 600px;">
				<h2 style="color: #333;">{self.title}</h2>
				<div style="background: #f8f9fa; padding: 10px; border-radius: 5px; margin: 10px 0;">
					<strong>Type:</strong> {self.notice_type}<br>
					<strong>Priority:</strong> {self.priority}<br>
					<strong>Published:</strong> {frappe.format(self.publish_date, "Date")}
				</div>
				<div style="margin: 20px 0;">
					{self.content}
				</div>
				<div style="margin-top: 20px;">
					<a href="{frappe.utils.get_url()}/app/notice/{self.name}" 
					   style="background: #007bff; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">
						View Notice
					</a>
				</div>
			</div>
			"""
			
			frappe.sendmail(
				recipients=[user_doc.email],
				subject=subject,
				message=message,
				header=["Notice Notification", "blue"]
			)
		except Exception as e:
			frappe.log_error(f"Failed to send notice email to {user}: {str(e)}")
	
	@frappe.whitelist()
	def mark_as_read(self, user=None):
		"""Mark notice as read by current or specified user"""
		if not user:
			user = frappe.session.user
		
		# Update or create read status
		read_status = frappe.db.get_value("Notice Read Status", {
			"notice": self.name,
			"user": user
		}, "name")
		
		if read_status:
			frappe.db.set_value("Notice Read Status", read_status, {
				"read_at": frappe.utils.now(),
				"ip_address": frappe.local.request.environ.get('REMOTE_ADDR') if frappe.local.request else None
			})
		else:
			# Create new read status
			read_status_doc = frappe.get_doc({
				"doctype": "Notice Read Status",
				"notice": self.name,
				"user": user,
				"read_at": frappe.utils.now(),
				"ip_address": frappe.local.request.environ.get('REMOTE_ADDR') if frappe.local.request else None
			})
			read_status_doc.insert(ignore_permissions=True)
		
		frappe.db.commit()
		return True
	
	@frappe.whitelist()
	def mark_as_acknowledged(self, user=None):
		"""Mark notice as acknowledged by current or specified user"""
		if not user:
			user = frappe.session.user
		
		read_status = frappe.db.get_value("Notice Read Status", {
			"notice": self.name,
			"user": user
		}, "name")
		
		if read_status:
			frappe.db.set_value("Notice Read Status", read_status, "acknowledged_at", frappe.utils.now())
			frappe.db.commit()
			return True
		else:
			frappe.throw(_("Please mark the notice as read first"))
	
	@frappe.whitelist()
	def get_read_status_summary(self):
		"""Get summary of read status for this notice"""
		target_users = self.get_target_users()
		total_users = len(target_users)
		
		read_count = frappe.db.count("Notice Read Status", {
			"notice": self.name,
			"read_at": ["is", "set"]
		})
		
		acknowledged_count = frappe.db.count("Notice Read Status", {
			"notice": self.name,
			"acknowledged_at": ["is", "set"]
		})
		
		return {
			"total_users": total_users,
			"read_count": read_count,
			"acknowledged_count": acknowledged_count,
			"read_percentage": round((read_count / total_users) * 100, 1) if total_users > 0 else 0,
			"acknowledged_percentage": round((acknowledged_count / total_users) * 100, 1) if total_users > 0 else 0
		}


# Scheduled function to auto-expire notices
def auto_expire_notices():
	"""Auto-expire notices that have passed their expiry date"""
	expired_notices = frappe.get_all("Notice", 
		filters={
			"status": "Published",
			"expiry_date": ["<", nowdate()]
		}
	)
	
	for notice in expired_notices:
		frappe.db.set_value("Notice", notice.name, "status", "Expired")
	
	if expired_notices:
		frappe.db.commit()
		frappe.log_error(f"Auto-expired {len(expired_notices)} notices")


@frappe.whitelist()
def get_user_notices(user=None, limit=10):
	"""Get notices for current or specified user"""
	if not user:
		user = frappe.session.user
	
	# Get user's roles and department
	user_roles = frappe.get_roles(user)
	user_dept = frappe.db.get_value("Employee", {"user_id": user}, "department")
	
	# Build filter conditions
	conditions = []
	
	# Global notices
	conditions.append("n.is_global = 1")
	
	# User-specific notices
	conditions.append(f"""
		n.name IN (
			SELECT parent FROM `tabNotice Target User` 
			WHERE user = '{user}'
		)
	""")
	
	# Role-specific notices
	if user_roles:
		role_list = "', '".join(user_roles)
		conditions.append(f"""
			n.name IN (
				SELECT parent FROM `tabNotice Target Role` 
				WHERE role IN ('{role_list}')
			)
		""")
	
	# Department-specific notices
	if user_dept:
		conditions.append(f"""
			n.name IN (
				SELECT parent FROM `tabNotice Target Department` 
				WHERE department = '{user_dept}'
			)
		""")
	
	where_clause = " OR ".join([f"({condition})" for condition in conditions])
	
	notices = frappe.db.sql(f"""
		SELECT 
			n.name, n.title, n.content, n.notice_type, n.priority, 
			n.publish_date, n.expiry_date, n.status, n.allow_acknowledgment,
			nrs.read_at, nrs.acknowledged_at
		FROM `tabNotice` n
		LEFT JOIN `tabNotice Read Status` nrs ON (nrs.notice = n.name AND nrs.user = '{user}')
		WHERE n.status = 'Published' 
			AND (n.expiry_date IS NULL OR n.expiry_date >= '{nowdate()}')
			AND ({where_clause})
		ORDER BY 
			CASE n.priority 
				WHEN 'Critical' THEN 1 
				WHEN 'High' THEN 2 
				WHEN 'Medium' THEN 3 
				ELSE 4 
			END,
			n.publish_date DESC
		LIMIT {limit}
	""", as_dict=True)

	# print("notices", notices)
 
	return notices


@frappe.whitelist()
def get_popup_notices(user=None):
	"""Get notices that should be shown as popups for the current user"""
	if not user:
		user = frappe.session.user
	
	# Get user's roles and department
	user_roles = frappe.get_roles(user)
	user_dept = frappe.db.get_value("Employee", {"user_id": user}, "department")
	
	# Build filter conditions
	conditions = []
	
	# Global notices
	conditions.append("n.is_global = 1")
	
	# User-specific notices
	conditions.append(f"""
		n.name IN (
			SELECT parent FROM `tabNotice Target User` 
			WHERE user = '{user}'
		)
	""")
	
	# Role-specific notices
	if user_roles:
		role_list = "', '".join(user_roles)
		conditions.append(f"""
			n.name IN (
				SELECT parent FROM `tabNotice Target Role` 
				WHERE role IN ('{role_list}')
			)
		""")
	
	# Department-specific notices
	if user_dept:
		conditions.append(f"""
			n.name IN (
				SELECT parent FROM `tabNotice Target Department` 
				WHERE department = '{user_dept}'
			)
		""")
	
	where_clause = " OR ".join([f"({condition})" for condition in conditions])
	
	# Get notices that should show as popup and haven't been shown yet
	notices = frappe.db.sql(f"""
		SELECT 
			n.name, n.title, n.content, n.notice_type, n.priority, 
			n.publish_date, n.expiry_date, n.status, n.allow_acknowledgment, n.show_popup
		FROM `tabNotice` n
		LEFT JOIN `tabNotice Read Status` nrs ON (nrs.notice = n.name AND nrs.user = '{user}')
		WHERE n.status = 'Published' 
			AND n.show_popup = 1
			AND (n.expiry_date IS NULL OR n.expiry_date >= '{nowdate()}')
			AND ({where_clause})
			AND (nrs.name IS NULL OR nrs.read_at IS NULL)
		ORDER BY 
			CASE n.priority 
				WHEN 'Critical' THEN 1 
				WHEN 'High' THEN 2 
				WHEN 'Medium' THEN 3 
				ELSE 4 
			END,
			n.publish_date DESC
		LIMIT 3
	""", as_dict=True)
	
	return notices


@frappe.whitelist()
def get_unread_notice_count(user=None):
	"""Get count of unread notices for current user"""
	if not user:
		user = frappe.session.user
	
	# Get user's roles and department
	user_roles = frappe.get_roles(user)
	user_dept = frappe.db.get_value("Employee", {"user_id": user}, "department")
	
	# Build filter conditions
	conditions = []
	
	# Global notices
	conditions.append("n.is_global = 1")
	
	# User-specific notices
	conditions.append(f"""
		n.name IN (
			SELECT parent FROM `tabNotice Target User` 
			WHERE user = '{user}'
		)
	""")
	
	# Role-specific notices
	if user_roles:
		role_list = "', '".join(user_roles)
		conditions.append(f"""
			n.name IN (
				SELECT parent FROM `tabNotice Target Role` 
				WHERE role IN ('{role_list}')
			)
		""")
	
	# Department-specific notices
	if user_dept:
		conditions.append(f"""
			n.name IN (
				SELECT parent FROM `tabNotice Target Department` 
				WHERE department = '{user_dept}'
			)
		""")
	
	where_clause = " OR ".join([f"({condition})" for condition in conditions])
	
	# Count unread notices
	count = frappe.db.sql(f"""
		SELECT COUNT(DISTINCT n.name) as count
		FROM `tabNotice` n
		LEFT JOIN `tabNotice Read Status` nrs ON (nrs.notice = n.name AND nrs.user = '{user}')
		WHERE n.status = 'Published' 
			AND (n.expiry_date IS NULL OR n.expiry_date >= '{nowdate()}')
			AND ({where_clause})
			AND (nrs.name IS NULL OR nrs.read_at IS NULL)
	""", as_dict=True)
	
	return count[0].count if count else 0


@frappe.whitelist()
def mark_notice_as_read(notice_name, user=None):
	"""Helper function to mark a notice as read from popup"""
	if not user:
		user = frappe.session.user
	
	notice = frappe.get_doc("Notice", notice_name)
	return notice.mark_as_read(user)


@frappe.whitelist()
def mark_notice_as_acknowledged(notice_name, user=None):
	"""Helper function to mark a notice as acknowledged from popup"""
	if not user:
		user = frappe.session.user
	
	notice = frappe.get_doc("Notice", notice_name)
	return notice.mark_as_acknowledged(user)


@frappe.whitelist()
def get_notice_stats():
	"""Get overall notice statistics"""
	stats = {}
	
	# Total notices by status
	stats["by_status"] = frappe.db.sql("""
		SELECT status, COUNT(*) as count 
		FROM `tabNotice` 
		GROUP BY status
	""", as_dict=True)
	
	# Active notices (published and not expired)
	stats["active_count"] = frappe.db.count("Notice", {
		"status": "Published",
		"expiry_date": [">=", nowdate()]
	})
	
	# Notices expiring soon (next 7 days)
	next_week = add_days(nowdate(), 7)
	stats["expiring_soon"] = frappe.db.count("Notice", {
		"status": "Published",
		"expiry_date": ["between", [nowdate(), next_week]]
	})
	
	return stats
