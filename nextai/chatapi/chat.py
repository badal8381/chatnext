import frappe
import json
import datetime
import requests

@frappe.whitelist()
def get_test_message(**kwargs):
    kwargs=frappe._dict(kwargs)

    try:
        if kwargs.get('author') and kwargs.get('message') and kwargs.get('time'):
            author = kwargs['author']
            message = kwargs['message']
            time = kwargs['time']

            response = requests.post('https://chatnext.up.railway.app', json={
                'message': message,
            })
        
            if response.status_code != 200:
                raise Exception('API Call Failed')

            output_message = response.json()['output']

            return json.dumps({
                'success': True,
                'author': 'SYSTEM',
                'message': output_message,
                'time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })

        else:
            raise Exception('Invalid request')
    except Exception as e:
        return json.dumps({
            'success': False,
            'message': 'Error: ' + str(e)
        })