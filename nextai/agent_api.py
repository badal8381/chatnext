import frappe
import json
import requests
from nextai.utils import create_response
from nextai.config.api import API_URL

# /home/aloks/Office/frappe-bench/apps/nextai/nextai/agent.py
@frappe.whitelist(allow_guest=True)
def get_agent_response(**kwargs): 
    try:
        kwargs.pop('cmd')
        if not kwargs.get('site_url'): return create_response("Error", "Please Specify Site URL")
        session_id = kwargs.get('session_id')
        chat_history = get_user_chat_history(session_id)
        kwargs['chat_history'] = chat_history
        payload = json.dumps(kwargs)
        url = f"{API_URL}/api/method/chatnext_core.api.get_message"
        headers = {
            'Content-Type': 'application/json',
        }
        response = requests.request("POST", url, headers=headers, data=payload)
        frappe.logger('utils').exception(response.json())
        return response.json().get('message')
    except Exception as e:
        frappe.logger('utils').exception(e)
        return e

def get_user_chat_history(session_id):
    return frappe.db.get_list('Chatnext Conversation', {'session': session_id}, ['sender','message'], order_by='creation', ignore_permissions=True)