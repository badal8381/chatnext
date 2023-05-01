import frappe

def after_insert(self, method):
    create_push_notification(self)

def create_push_notification(self):
    try:
        user_id = self.for_user        
        # TODO: Get token From this user and Implement Push Notification
        frappe.logger('utils').exception('Push Notification Triggered')
        return
    except Exception as e:
        frappe.logger('utils').exception(e)
