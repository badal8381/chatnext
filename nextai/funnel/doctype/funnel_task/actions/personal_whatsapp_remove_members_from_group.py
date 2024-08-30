import json

import frappe
import requests

from nextai.funnel.doctype.funnel_task.actions.personal_whatsapp_create_group import (
    create_participants_array,
)
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)
from nextai.personal_whatsapp_integration.doctype.cn_pw_whatsapp_message.cn_pw_whatsapp_message import (
    format_whatsapp_group_id,
)


def personal_whatsapp_remove_members_from_group(action_node, variables):

    node_data = json.loads(action_node.data)
    waha_origin = frappe.db.get_single_value("Whatsapp Settings", "waha_origin")

    session_id = node_data["session_id"]
    session_id = format_with_variables(session_id, variables)

    group_id = format_with_variables(node_data["group_id"], variables)
    group_id = format_whatsapp_group_id(group_id)

    participants = format_with_variables(node_data["participants"], variables)
    participants = create_participants_array(participants)

    url = f"{waha_origin}/api/{session_id}/groups/{group_id}/participants/remove"

    payload = json.dumps({"participants": participants})

    headers = {"accept": "*/*", "Content-Type": "application/json"}

    response = requests.request("POST", url, headers=headers, data=payload)

    return {"result": response.json()}
