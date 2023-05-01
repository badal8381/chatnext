import frappe
from nextai.utils import create_request
import json
import requests

def after_insert(self, method):
    create_push_notification(self)

def create_push_notification(self):
    try:
        """
        Array of tokens should be in this format: 
            ["ExponentPushToken[zzzzzzzzzzzzzzzzzzzzzz]","ExponentPushToken[aaaaaaaaaaaaaaaaaaaaaa]"]
        """
        if not frappe.db.exists('Mobile Push Notification', {'user_id': self.for_user}): return       
        user_tokens = [
            f"ExponentPushToken[{i.get('token')}]" for i in 
            frappe.db.get_list('Mobile Push Notification', {'user_id': self.for_user}, 'token', ignore_permissions=True)
        ]
        url = "https://exp.host/--/api/v2/push/send"
        payload = json.dumps({
            "to": user_tokens,
            "body": str(self.email_content)
        })
        headers = {
        'Content-Type': 'application/json'
        }
        response = requests.request("POST", url, headers=headers, data=payload)
        frappe.logger('utils').exception(response.text)
    except Exception as e:
        frappe.logger('utils').exception(e)


