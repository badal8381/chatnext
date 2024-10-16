import json

import requests

from nextai.config.api import WAHA_HOST, WAHA_API_KEY
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)
from nextai.personal_whatsapp_integration.doctype.cn_pw_whatsapp_message.cn_pw_whatsapp_message import (
    format_whatsapp_group_id,
)


def personal_whatsapp_leave_group(action_node, variables):
    node_data = json.loads(action_node.data)
    session_id = node_data["session_id"]
    group_id = format_with_variables(node_data["group_id"], variables)

    session_id = format_with_variables(session_id, variables)
    group_id = format_whatsapp_group_id(group_id)
    url = f"{WAHA_HOST}/api/{session_id}/groups/{group_id}/leave"
    headers = {
        "X-Api-Key": WAHA_API_KEY,
        "Content-Type": "application/json",
    }

    requests.request("POST", url, headers=headers)

    return {}
