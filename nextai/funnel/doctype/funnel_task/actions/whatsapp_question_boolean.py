import json
from nextai.funnel.doctype.funnel_task import action_return_keys, task_states
from nextai.funnel.doctype.funnel_task.actions.send_message_whatsapp import send_message_whatsapp
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables
from nextai.funnel.doctype.funnel_task.utils.logger import debug
from nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message import send_message


def whatsapp_question_boolean(action_node, variables):
    if not variables.get("whatsapp_contact"):
        raise Exception("No whatsapp contact found in variables")
    node_data = json.loads(action_node.data)

    yes_field = node_data.get("yes_field")
    no_field = node_data.get("no_field")

    interactive_message_data = [{
        'type': "reply",
        'reply': {
            'id': "yes_field",
            'title': yes_field or "Yes"
        }
    }, {
        'type': "reply",
        'reply': {
            'id': "no_field",
            'title': no_field or "No"
        }
    }]

    message_body = node_data.get("message")
    if message_body:
        message_body = format_with_variables(message_body, variables)

    send_message(variables.get(
        "whatsapp_contact"), message_body, message_type="Button",
        interactive_message_data=interactive_message_data)

    task_name = variables["task_name"]
    workflow_name = variables["workflow_name"]
    create_new_task(workflow_name, action_node.id, action_node.id,
                    task_name, status=task_states.AWAITING_TRIGGER)

    return {
        action_return_keys.skip_task_creation: True,
    }
