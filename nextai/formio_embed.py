import frappe
import json
from werkzeug.wrappers import Response

@frappe.whitelist(allow_guest=True)
def get_web_form_data(**kwargs):
    try:
        web_form_name = kwargs.get('web_form_name')
        
        if web_form_name:
            web_form = frappe.get_doc('Web Form', web_form_name)
            form_data = web_form.custom_form_data

            # Parse the JSON string into a Python dictionary
            parsed_form_data = json.loads(form_data)

            response = Response(json.dumps(parsed_form_data), status=200, content_type='application/json')
            return response
        else:
            raise Exception('Invalid request. Please provide a web_form_name parameter.')
    except Exception as e:
        response_data = {'success': False, 'message': str(e)}
        response = Response(json.dumps(response_data), status=500, content_type='application/json')
        return response
