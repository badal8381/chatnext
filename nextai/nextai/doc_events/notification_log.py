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
        if not frappe.db.exists("Mobile Push Token", {"user_id": self.for_user}):
            return
        user_tokens = [
            i.get("token")
            for i in frappe.db.get_list(
                "Mobile Push Token",
                {"user_id": self.for_user},
                "token",
                ignore_permissions=True,
            )
        ]
        url = EXPO_URL
        if self.document_name:
            link = f"/app/{self.document_type.lower()}/{self.document_name}"
            data = {"type": "redirect", "route": link}
        else:
            data = {"id": ""}

        html = self.subject
        # Email Content comes with this format: "<div>This is a sample message </div>"
        # Use regular expressions to find the text content inside the div element
        message = frappe.utils.strip_html_tags(html)
        if message:
            content = message
        else:
            content = self.subject

        payload = json.dumps({"to": user_tokens, "body": content, "data": data, "sound": "default"})
        headers = {"Content-Type": "application/json"}
        response = requests.request("POST", url, headers=headers, data=payload)
        frappe.logger("utils").exception(response.text)
    except Exception as e:
        frappe.logger("utils").exception(e)
