import frappe
import json
import requests
from nextai.config.api import EXPO_URL
import re

def after_insert(self, method):
    create_push_notification(self)

def create_push_notification(self):
    try:
        """
        Array of tokens should be in this format: 
            ["ExponentPushToken[zzzzzzzzzzzzzzzzzzzzzz]","ExponentPushToken[aaaaaaaaaaaaaaaaaaaaaa]"]
        """
        if not frappe.db.exists('Mobile Push Token', {'user_id': self.for_user}): return       
        user_tokens = [
            i.get('token') for i in 
            frappe.db.get_list('Mobile Push Token', {'user_id': self.for_user}, 'token', ignore_permissions=True)
        ]
        url = EXPO_URL
        if self.document_name:
            data = {"id":["Form", self.document_type, self.document_name]}
        else:
            data = {"id": ""}

        html = self.email_content
        # Email Content comes with this format: "<div>This is a sample message </div>"
        # Use regular expressions to find the text content inside the div element
        match = re.search(r'<div>(.*?)</div>', html)
        if match:
            text_content = match.group(1)
            # Remove any HTML tags 
            text_content = re.sub('<.*?>', '', text_content)
            content = text_content
        else:
            content = self.email_content

        payload = json.dumps({
            "to": user_tokens,
            "body": content,
            "data": data
        })
        headers = {
            'Content-Type': 'application/json'
        }
        response = requests.request("POST", url, headers=headers, data=payload)
        frappe.logger('utils').exception(response.text)
    except Exception as e:
        frappe.logger('utils').exception(e)


