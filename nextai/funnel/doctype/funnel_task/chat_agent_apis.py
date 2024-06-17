import frappe

from nextai.funnel.doctype.funnel_task.utils.set_funnel_user import set_funnel_user
from nextai.utils import send_authorized_core_request


def interact_with_ai(assistant_id, thread_id, user_input):
    core_method = 'chatnext_core.clients.ai_assistant_client.send_message'
    payload = {
        'assistant_id': assistant_id,
        'thread_id': thread_id,
        'user_input': user_input
    }
    response = send_authorized_core_request(payload, "POST", core_method)
    return response.json().get('message')


def create_thread():
    core_method = 'chatnext_core.clients.ai_assistant_client.create_thread'
    response = send_authorized_core_request({}, "GET", core_method)
    return response.json().get('message')


def frappe_type_to_openai_type(frappe_type):
    if frappe_type == 'Data' or frappe_type == 'JSON' or frappe_type == 'HTML':
        return 'string'
    if frappe_type == 'Check':
        return 'boolean'
    if frappe_type == 'Int' or frappe_type == 'Float':
        return 'number'
    if frappe_type == 'Select':
        return 'string'  # TODO: make this enum
    return None


def format_field(field):
    field_label = field.get('name').get('label')
    field_name = field.get('name').get('value')
    field_type = field.get('name').get('type')
    is_required = field.get('required')
    field_description = field.get('description')
    parameter_type = frappe_type_to_openai_type(field_type)
    if not parameter_type:
        raise Exception("Field", field_name, "has an unsupported type", field_type)
    return {
        'name': field_name,
        'type': parameter_type,
        'required': is_required,
        'description': field_description or field_label
    }


def format_custom_field(field):
    field_name = field.get('name')
    field_type = field.get('type')
    is_required = field.get('required')
    field_description = field.get('description')
    return {
        'name': field_name,
        'type': field_type,
        'required': is_required,
        'description': field_description or field_name
    }


def get_openai_api_key():
    return frappe.db.get_single_value('Chatnext Settings', 'openai_api_key')


@frappe.whitelist()
def create_chat_agent(**kwargs):
    set_funnel_user()
    api_key = get_openai_api_key()
    agent_name = kwargs.get('agent_name')
    is_custom = kwargs.get('is_custom')
    doctypefields = kwargs.get('doctypefields')
    fields = kwargs.get('fields')
    chat_bot_personality = kwargs.get('chat_bot_personality')
    other_instructions_for_the_bot = kwargs.get('other_instructions_for_the_bot')
    doc_parameters = [format_custom_field(field) for field in fields] if is_custom \
        else [format_field(field) for field in doctypefields]
    function_parameters = {}
    for parameter in doc_parameters:
        function_parameters[parameter.get('name')] = {
            'type': parameter.get('type'),
            'description': parameter.get('description')
        }
    required_params = [parameter.get('name') for parameter in doc_parameters if parameter.get('required')]
    parameter_instructions = ''
    if len(doc_parameters) > 0:
        parameter_instructions = '\n'.join(
            [f"""{parameter.get('name')} ({parameter.get('type')}) - {parameter.get('description')}""" for parameter in
             doc_parameters])

        parameter_instructions = f"""
Ask the user for the following information:
{parameter_instructions}
"""

    required_instructions = ''
    if len(required_params) > 0:
        required_instructions = f"""
User Must Provide: {', '.join(required_params)}
"""

    instructions = f"""{chat_bot_personality}
{parameter_instructions}{required_instructions}
{other_instructions_for_the_bot}"""
    tools = [{
        "type": "function",
        "function": {
            "name": "create_json_from_user_input",
            "description": "Create a JSON object from the users answers",
            "parameters": {
                "type": "object",
                "properties": function_parameters,
                "required": required_params
            }
        }
    }]

    core_method = 'chatnext_core.clients.ai_assistant_client.create_assistant?all_fields=1'
    response = send_authorized_core_request({
        'name': agent_name,
        'instructions': instructions,
        'tools': tools,
        'api_key': api_key or ""
    }, "POST", core_method)
    return response.json().get('message')


@frappe.whitelist()
def get_ai_assistant_list():
    set_funnel_user()
    api_key = get_openai_api_key()
    core_method = 'chatnext_core.clients.ai_assistant_client.get_list'
    if api_key:
        core_method += '?api_key=' + api_key
    response = send_authorized_core_request({}, "GET", core_method)
    return response.json().get('message')


@frappe.whitelist()
def delete_ai_assistant(**kwargs):
    assistant_id = kwargs.get('id')
    api_key = get_openai_api_key()
    set_funnel_user()
    core_method = 'chatnext_core.clients.ai_assistant_client.delete_assistant?assistant_id=' + assistant_id
    if api_key:
        core_method += '&api_key=' + api_key
    response = send_authorized_core_request({}, "DELETE", core_method)
    return response.json().get('message')
