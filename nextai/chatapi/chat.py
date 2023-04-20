import frappe
import json
import datetime
import requests
from nextai.config.api import API_URL
import uuid

@frappe.whitelist()
def send_message_to_server(**kwargs):
    kwargs=frappe._dict(kwargs)
    try:
        if kwargs.get('author') and kwargs.get('message') and kwargs.get('time'):
            author = kwargs['author']
            message = kwargs['message']
            time = kwargs['time']

            user_conversation = frappe.get_doc({
                'id': str(uuid.uuid4()),
	            'doctype': 'Chatnext Conversation',
	            'channel': author,
	            'sender': 'USER',
                'message': message,
                'created_at': time
            })
            user_conversation.insert()

            
            payload = json.dumps({
            "message": str(message),
            "site_url": frappe.utils.get_url() ,
            "user_id": frappe.session.user
            })
            headers = {
            'Content-Type': 'application/json'
            }

            response = requests.request("POST", API_URL, headers=headers, data=payload)
                    
            if response.status_code != 200:
                raise Exception('API Call Failed')

            output_message = response.json()['output']

            bot_conversation_id = str(uuid.uuid4())
            bot_conversation = frappe.get_doc({
                'id': bot_conversation_id,
	            'doctype': 'Chatnext Conversation',
	            'channel': author,
	            'sender': 'SYSTEM',
                'message': output_message,
                'created_at': datetime.datetime.now().isoformat()
            })
            bot_conversation.insert()

            return json.dumps({
                'success': True,
                'id': bot_conversation_id,
                'author': 'SYSTEM',
                'message': output_message,
                'time': datetime.datetime.now().isoformat()
            })
        else:
            frappe.logger("chatnext").log("API FAILED")
            frappe.logger("chatnext").log(str(payload))
            raise Exception('Invalid request')
    except Exception as e:
        frappe.logger("chatnext").error(e)
        return json.dumps({
            'success': False,
            'message': 'Error: ' + str(e)
        })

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
            return json.dumps({
                'success': True,
            })
        else:
            raise Exception('Invalid request')
    except Exception as e:
        return json.dumps({
            'success': False,
            'message': 'Error: ' + str(e)
        })