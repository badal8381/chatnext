import time
import requests
import hashlib
import json
import frappe

from datetime import datetime, timedelta

from nextai.funnel.doctype.funnel_task import action_return_keys, task_states
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables


# Define constants
API_VERSION = "v18.0"  # Update API version as needed
BASE_URL = f"https://graph.facebook.com/{API_VERSION}/"

def send_fb_conversion_offline(action_node, variables):   
    node_data = json.loads(action_node.data)
    # frappe.logger("funnel").exception(json.dumps(node_data))


    # frappe.logger("funnel").exception(json.dumps(variables,default=str))
    
    #the node_data is the data of the action node can be change according to the form name 
    event_name = node_data.get("eventName")
    currency = node_data.get("currency")
    value = node_data.get("value")
    fetch_from_contact = node_data.get("fetchFromContact")
    custom_data = node_data.get("customdata")
    order_id = node_data.get("orderid")
    item_id = node_data.get("itemId")
    contact = node_data.get("contact")
    contact_details=node_data.get("contactDetails")

    # frappe.logger("funnel").exception("value")    

    contact = format_with_variables(contact, variables)
    custom_data = format_with_variables(custom_data, variables)
    value = format_with_variables(value, variables)
    order_id = format_with_variables(order_id, variables)
    item_id = format_with_variables(item_id, variables)
    contact_details = format_with_variables(contact_details, variables)



    contact_data=None
    phone=None
    email=None

    values = {
        'contact': contact,
    }
    if fetch_from_contact:
        contact_data = frappe.db.sql("""
            SELECT *
            FROM `tabContact`
            WHERE `from` = %(contact)s
        """, values=values, as_dict=1)

        if not len(contact_data):
            raise Exception("No contact_details found")    

        phone= contact
        email = contact_data[0].get("email")
    else:
        #change according to the obj structure
        contact_details_obj = json.loads(contact_details)

        phone = contact_details_obj.get("phone")
        email = contact_details_obj.get("email")

        if not phone:
            raise Exception("Phone number not found")
        if not email:
            raise Exception("Email not found")

    
    dataset_id= frappe.db.get_single_value("Whatsapp Settings", "dataset_id")

    # Set the endpoint URL
    url = f"{BASE_URL}{dataset_id}/events" if dataset_id else f"{BASE_URL}me/events"


    # Set headers with access token and content type
    access_token = frappe.utils.password.get_decrypted_password(
            "Whatsapp Settings", "Whatsapp Settings", "access_token"
        ) # just a overview that can be change with the given path
    

    headers = {"Authorization":f"Bearer {access_token}","Content-Type": "application/json"}

    event_time = int(time.time())  # Current time as event time

    # Prepare data payload
    data = {
        "action_source": "physical_store",  # Set action_source as per documentation
        "event_name": event_name,
        "event_time": event_time,
        "user_data": {
            "em": hashlib.sha256(email.encode()).hexdigest(),
            "ph": hashlib.sha256(phone.encode()).hexdigest(),
        },
        "custom_data": {
            "currency": currency,
            "value": value,
            "custom_data": custom_data,
            "order_id": order_id,
            "item_number": item_id
        }
    }


    # Send the POST request
    response = requests.post(url, headers=headers, json={"data": [data]})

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
# Example usage (uncomment if needed)
# send_offline_event("Purchase", "INR", 123.45, {"email": "user@example.com", "phone": "1234567890", "contents": [{"id": "product123", "quantity": 1}]}, "order123", "item123", "<DATASET_ID>")