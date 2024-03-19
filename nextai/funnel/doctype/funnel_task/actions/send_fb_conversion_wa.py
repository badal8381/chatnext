import json
from datetime import datetime, timedelta
import frappe
import time
import requests


from nextai.funnel.doctype.funnel_task import action_return_keys, task_states
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables

# Define constants
API_VERSION = "v18.0"  # Update API version as needed
BASE_URL = f"https://graph.facebook.com/{API_VERSION}/"


def send_fb_conversion_wa(action_node, variables):
    node_data = json.loads(action_node.data)
    # frappe.logger("funnel").exception(json.dumps(node_data))
    # frappe.logger("funnel").exception("variables")

    frappe.logger("funnel").exception(json.dumps(variables,default=str))
    # frappe.logger("funnel").exception("next line")


    contact= variables.get("contact_name")
    if not contact :
        raise Exception("contact_name is needed")
    
    values = {
        'contact': contact,
    }

    messages = frappe.db.sql("""
        SELECT  referral_ctwa_clid
        FROM `tabWhatsApp Message` 
        WHERE `from` = %(contact)s
            and referral_ctwa_clid is not null
        limit 1
    """, values=values, as_dict=1)

    if not len(messages):
        raise Exception("No referral data found")


    event_name = node_data.get("eventName")
    currency = node_data.get("currency")
    value = node_data.get("value")

    value = format_with_variables(value, variables)

    page_id = frappe.db.get_single_value("Whatsapp Settings", "page_id")
    ctwa_clid = messages[0].get("referral_ctwa_clid")

    if not page_id :
        raise Exception("No page_id data found")
    if not ctwa_clid :
        raise Exception("No ctwa_clid data found")

    dataset_id = frappe.db.get_single_value("Whatsapp Settings", "dataset_id")
    # Set the endpoint URL
    url = f"{BASE_URL}{dataset_id}/events"

    # Set headers with access token and content type
    ACCESS_TOKEN = frappe.utils.password.get_decrypted_password(
            "Whatsapp Settings", "Whatsapp Settings", "access_token"
        )
    
    headers = {"Authorization": f"Bearer {ACCESS_TOKEN}", "Content-Type": "application/json"}

    # Capture user input for all parameters
    event_time = int(time.time())  # Current time as event time


    data = {
        "data": [
            {
                "event_name": event_name,
                "event_time": event_time,
                "action_source": "business_messaging",
                "messaging_channel": "whatsapp",
                "user_data": {
                    "page_id":page_id ,
                    "ctwa_clid": ctwa_clid
                },
                "custom_data": {
                    "currency": currency,
                    "value": value
                }
            }
        ]
    }
    # Send the POST request
    response = requests.post(url, headers=headers, json=data)

    # Check the status code of the response
    if response.status_code == 200:
        return {
            action_return_keys.result:"Success",
        }
    else:
        if response.content:
            raise Exception(f"Error sending event: {response.content}")
        raise Exception(f"Error sending event: {response.status_code}")
    
    return{}