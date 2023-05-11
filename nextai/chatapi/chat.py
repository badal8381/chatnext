import frappe
import json
import datetime
import requests
from nextai.config.api import API_URL
from nextai.utils import create_response
import uuid
from werkzeug.wrappers import Response

@frappe.whitelist()
def send_message_to_server(**kwargs):
    kwargs.pop('cmd')
    kwargs=frappe._dict(kwargs)
    try:
        if kwargs.get('id') and kwargs.get('message') and kwargs.get('time'):
            id = kwargs['id']
            message = kwargs['message']
            time = kwargs['time']
            session = kwargs['session_id']

            user_conversation = frappe.get_doc({
                'id': id,
	            'doctype': 'Chatnext Conversation',
	            'channel': frappe.session.user,
	            'sender': 'USER',
                'message': message,
                'created_at': time,
                'session': session
            })
            user_conversation.insert()

            site_url = frappe.utils.get_url()
            chat_history = get_user_chat_history(session)
            route_data = get_route_data(kwargs.get("route_path"))
            payload = json.dumps({
                'chat_history': chat_history,
                'route_data': route_data,
                'site_url': site_url,
                'message': str(message),
                'user_id': frappe.session.user
            })
            url = f"{API_URL}/api/method/chatnext_core.api.get_message"
            headers = {
                'Content-Type': 'application/json',
            }
            response = requests.request("POST", url, headers=headers, data=payload)
            frappe.logger('utils').exception(response.json())

            output_message = response.json()['message']['output']

            bot_conversation_time = datetime.datetime.now().isoformat()
            bot_conversation_id = str(uuid.uuid4())
            bot_conversation = frappe.get_doc({
                'id': bot_conversation_id,
	            'doctype': 'Chatnext Conversation',
	            'channel': frappe.session.user,
	            'sender': 'BOT',
                'message': output_message,
                'created_at': bot_conversation_time,
                'session': session
            })
            bot_conversation.insert()

            data = json.dumps({
                'success': True,
                'id': bot_conversation_id,
                'author': 'BOT',
                'message': output_message,
                'time': bot_conversation_time
            })
            response = Response(data, status=201, mimetype='application/json')
            return response

        else:
            frappe.logger("chatnext").log("API FAILED")
            frappe.logger("chatnext").log(str(payload))
            raise Exception('Invalid request')

    except Exception as e:
        frappe.logger("chatnext").error(e)
        data = json.dumps({'success': False, 'message': str(e)[0:200]})
        response = Response(data, status=400, mimetype='application/json')
        return response

def get_user_chat_history(session_id):
    return frappe.db.get_list('Chatnext Conversation', {'session': session_id}, ['sender','message'], order_by='creation', ignore_permissions=True)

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

@frappe.whitelist()
def get_older_messages(**kwargs):
    kwargs = frappe._dict(kwargs)
    try:
        if kwargs.get('author'):
            author = kwargs['author']
            older_messages = frappe.get_all('Chatnext Conversation', fields=['*'], order_by='creation desc', filters={
                'channel': author
            })
            return json.dumps({
                'success': True,
                'messages': older_messages
            }, default=str)
        else:
            raise Exception('Invalid request')
    except Exception as e:
        return json.dumps({
            'success': False,
            'message': 'Error: ' + str(e)
        })

@frappe.whitelist()
def vote_to_response(**kwargs):
    kwargs = frappe._dict(kwargs)
    try:
        if kwargs.get('id') and kwargs.get('vote'):
            id = kwargs['id']
            vote = kwargs['vote']
            conversation = frappe.get_doc('Chatnext Conversation', id)
            conversation.vote = vote
            conversation.save()

            response = Response(json.dumps({'success': True, 'message': 'Voted successfylly', 'vote': vote}), status=200, mimetype='application/json')
            return response
        else:
            raise Exception('Invalid request')
    except Exception as e:
        response = Response(json.dumps({'success': False, 'message': 'Failed to Vote'}), status=500, mimetype='application/json')
        return response