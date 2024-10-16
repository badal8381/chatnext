import json

import requests

from nextai.config.api import WAHA_HOST, WAHA_API_KEY
from nextai.funnel.doctype.funnel_task.actions.personal_whatsapp_create_group import (
    create_participants_array,
)
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)
from nextai.personal_whatsapp_integration.doctype.cn_pw_whatsapp_message.cn_pw_whatsapp_message import (
    format_whatsapp_group_id,
)


def personal_whatsapp_add_members_to_group(action_node, variables):
    headers = {
        "X-Api-Key": WAHA_API_KEY,
        "accept": "*/*",
        "Content-Type": "application/json",
    }
    node_data = json.loads(action_node.data)
    session_id = node_data["session_id"]
    group_id = format_with_variables(node_data["group_id"], variables)

    session_id = format_with_variables(session_id, variables)
    group_id = format_whatsapp_group_id(group_id)
    participants = format_with_variables(node_data["participants"], variables)
    participants = create_participants_array(participants)
    url = f"{WAHA_HOST}/api/{session_id}/groups/{group_id}/participants/add"

    payload = json.dumps({"participants": participants})

    res = requests.request("POST", url, headers=headers, data=payload)

    return {"result": node_data}
