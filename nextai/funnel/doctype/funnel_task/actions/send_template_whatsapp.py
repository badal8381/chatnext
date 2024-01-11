import json
import re

from nextai.api.webhook.whatsapp import create_or_get_contact
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables
from nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message import send_templated_message


def send_template_whatsapp(action_node, variables):
    node_data = json.loads(action_node.data)

    whatsapp_template_parameters = []
    for parameter in node_data.get("whatsapp_template_parameters") or []:
        formatted_parameter = format_with_variables(parameter["parameter"], variables)
        whatsapp_template_parameters.append(formatted_parameter)

    template_data = []
    for parameter in whatsapp_template_parameters:
        template_data.append({
            "type": "text",
            "text": str(parameter or "")
        })

    template = node_data["whatsapp_template"]
    whatsapp_id = node_data["whatsapp_id"]
    if whatsapp_id:
        whatsapp_id = format_with_variables(whatsapp_id, variables)
        whatsapp = str(whatsapp_id).strip()

        if whatsapp.startswith("+"):
            whatsapp = whatsapp[1:]

        if not re.compile("^([0-9]*)$").match(whatsapp):
            raise Exception("Invalid whatsapp id (contains non-numeric characters):" + whatsapp)
        elif len(whatsapp) < 10:
            raise Exception('Invalid whatsapp id (length less than 10):' + whatsapp)
        elif len(whatsapp) > 12:
            raise Exception('Invalid whatsapp id (length greater than 12):' + whatsapp)
        else:
            if len(whatsapp) == 10:
                whatsapp = "91" + whatsapp

            contact = create_or_get_contact(whatsapp, whatsapp)
            
            message = send_templated_message(contact.name, template, json.dumps(template_data))
            variables["sent_templated_message"] = message.as_dict() 
            if not variables.get("contact_name"):
                variables["contact_name"] = contact
    else:
        raise Exception("No whatsapp id found")
    return {}
