import datetime
import json
import uuid

import frappe
import requests

API_URL = frappe.get_site_config().get('chatnext_core_origin') or 'https://chatnext.hybrowlabs.com'


def core_request(payload, method, request_type):
    url = f"{API_URL}/api/method/chatnext_core.chatbot.{method}"
    user_id = frappe.session.user
    client = frappe.get_doc('User', user_id)
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'token {client.chatnext_api_key}:{client.chatnext_api_secret}'
    }
    return requests.request(request_type, url, headers=headers, data=payload).json()


@frappe.whitelist()
def bot_response(**kwargs):
    current_time = datetime.datetime.utcnow().isoformat() + "Z"
    id = str(uuid.uuid4())
    session = kwargs.get("session")
    message = kwargs.get("message")
    channel = kwargs.get("user_id")

    doc = frappe.get_doc({
        'doctype': "Chatnext Conversation",
        'id': id,
        'sender': "BOT",
        'created_at': current_time,
        'channel': channel,
        'message': message,
        'session': session,
    })
    doc.insert(ignore_permissions=True)
    doc.reload()

    payload_data = {'message': message, 'id': id}

    frappe.publish_realtime(event="BOT_RESPONSE", message=json.dumps(payload_data, default=str),
                            user=frappe.session.user)


@frappe.whitelist()
def bot_reply(**kwargs):
    id = kwargs.get("id")
    sender = kwargs.get("sender")
    message = kwargs.get("message")
    created_at = kwargs.get("created_at")
    session = kwargs.get("session")

    user_id = frappe.session.user
    common_data = {
        'channel': user_id,
        'message': message,
        'session': session,
    }

    host = frappe.get_site_config().get('host_name')
    payload = json.dumps({
        "site_url": host or "http://127.0.0.1:8000",
        **common_data
    })

    bot_acknowledgement = core_request(payload, "get_ai_answer", "GET")

    if 'status' in bot_acknowledgement["message"] and bot_acknowledgement["message"]["status"] == "OK":
        doc = frappe.get_doc({
            'doctype': "Chatnext Conversation",
            'id': id,
            'sender': sender,
            'created_at': created_at,
            **common_data
        })
        doc.insert(ignore_permissions=True)
        doc.reload()
        return {'success': True, 'status': "OK"}

    raise Exception('Unable to connect chatnext bot.')
