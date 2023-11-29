import json

from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables
from nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message import send_message


def send_message_whatsapp(action_node, variables):
    if not variables.get("whatsapp_contact"):
        raise Exception("No whatsapp contact found in variables")
    node_data = json.loads(action_node.data)

    is_buttons = node_data.get("reply_options_type") == "button"
    is_list = node_data.get("reply_options_type") == "list"

    message_type = "Button" if is_buttons else (
        "Interactive" if is_list else "Text")

    interactive_message_data = None

    if is_buttons:
        list_data = json.loads(json.dumps(node_data.get("button")))
        interactive_message_data = []

        for option in list_data:
            option_data = option['option']
            if option_data:
                option_data = format_with_variables(option_data, variables)
            interactive_message_data.append({
                'type': "reply",
                'reply': {
                    'id': option_data,
                    'title': option_data
                }
            })
    elif is_list:
        list_data = json.loads(json.dumps(node_data.get("list")))
        interactive_message_data = []
        list_option_rows = []

        i = 0
        for option in list_data:
            option_data = option['option']
            description = option.get('description') or ""
            if option_data:
                option_data = format_with_variables(option_data, variables)
                list_option_rows.append({
                    'id': "ans-" + str(i),
                    'title': option_data,
                    'description': description
                })
                i += 1
        interactive_message_data.append({
            'title': "",
            'rows': list_option_rows
        })
    message_body = node_data.get("message")
    if message_body:
        message_body = format_with_variables(message_body, variables)
    send_message(variables.get(
        "whatsapp_contact"), message_body, message_type=message_type,
        interactive_message_data=interactive_message_data or None)
    return {}
