import json

import frappe
import requests

from nextai.config.api import API_URL
from nextai.utils import create_response


@frappe.whitelist(allow_guest=True)
def get_agent_response(**kwargs):
    try:
        kwargs.pop('cmd')
        if not kwargs.get('site_url'): return create_response("Error", "Please Specify Site URL")
        session_id = kwargs.get('session_id')
        chat_history = get_user_chat_history(session_id)
        route_data = get_route_data(kwargs.get("route_path"))
        kwargs['chat_history'] = chat_history
        kwargs['route_data'] = route_data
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
    return frappe.db.get_list('Chatnext Conversation', {'session': session_id}, ['sender', 'message'],
                              order_by='creation', ignore_permissions=True)


def get_route_data(route_path):
    if not route_path: return {}
    # Route Path Will be in this format => ['Form', 'DocType', 'CP2P Settings']
    if route_path[0] == 'Form':
        return {route_path[1]: route_path[2]}
    elif route_path[0] == 'Workspaces':
        return {route_path[0]: route_path[1]}
    else:
        # TODO: Extract Report Name etc
        return {}
