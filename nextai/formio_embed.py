import frappe
import json
import re
from werkzeug.wrappers import Response

# Convert camelCase to snake_case


def camel_to_snake(key):
    s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', key)
    return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()


@frappe.whitelist(allow_guest=True)
def get_web_form_data(**kwargs):
    try:
        if frappe.request and frappe.request.method == "POST":
            data = kwargs.get("data")

            web_form_name = frappe.request.args.get('web_form_name')

            web_form = frappe.get_doc('Web Form', web_form_name)
            form_doc_type = web_form.doc_type

            data.pop('submit', None)

            snake_case_data = {camel_to_snake(key): value for key, value in data.items()}

            added_properties = {"doctype": form_doc_type, "web_form": web_form_name}
            submitted_data = {**snake_case_data, **added_properties}

            frappe.form_dict.web_form = web_form_name
            frappe.form_dict.data = json.dumps(submitted_data)

            doc = frappe.website.doctype.web_form.web_form.accept(web_form=web_form_name, data=json.dumps(submitted_data))

            response_data = {
                'web_form_name': web_form_name,
                'doc_type': form_doc_type,
                'doc': str(doc)
            }

            return Response(json.dumps(response_data), status=200, content_type='application/json')
        else:
            web_form_name = kwargs.get('web_form_name')

            if web_form_name:
                web_form = frappe.get_doc('Web Form', web_form_name)
                form_data = web_form.custom_form_data

                # Parse the JSON string into a Python dictionary
                parsed_form_data = json.loads(form_data)

                return Response(json.dumps(parsed_form_data), status=200, content_type='application/json')
            else:
                raise Exception('Invalid request. Please provide a web_form_name parameter.')
    except Exception as e:
        response_data = {'success': False, 'message': str(e)}
        return Response(json.dumps(response_data), status=500, content_type='application/json')


@frappe.whitelist(allow_guest=True)
def get_form_styles(**kwargs):
    web_form_name = kwargs.get('web_form_name')

    if web_form_name:
        web_form = frappe.get_doc('Web Form', web_form_name)
        form_styles = web_form.custom_css_style

        if form_styles:
            # Parse the JSON string into a Python dictionary
            parsed_form_styles = json.loads(form_styles)

            return Response(json.dumps(parsed_form_styles), status=200, content_type='application/json')
        else:
            return Response(json.dumps({}), status=200, content_type='application/json')

    raise Exception('Invalid request. Please provide a web_form_name parameter.')
