import json

from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)
from nextai.personal_whatsapp_integration.doctype.cn_pw_whatsapp_message.cn_pw_whatsapp_message import (
    format_whatsapp_id,
    format_whatsapp_group_id,
)
from nextai.personal_whatsapp_integration.doctype.utils import waha_api_dispatcher


def create_participants_array(participants: str):
    ids = participants.split(",")
    participant_list = []
    for id_ in ids:
        trimmed_id = id_.strip()
        user_id = format_whatsapp_id(trimmed_id)
        participant_list.append({"id": user_id})

    return participant_list


def personal_whatsapp_create_group(action_node, variables):
    node_data = json.loads(action_node.data)
    session_id = node_data["session_id"]
    group_name = node_data["group_name"]
    participants = node_data["participants"]

    session_id = format_with_variables(session_id, variables)
    group_name = format_with_variables(group_name, variables)
    participants = format_with_variables(participants, variables)

    url = f"/api/{session_id}/groups"

    participants = create_participants_array(participants)

    payload = json.dumps({"name": group_name, "participants": participants})
    res = waha_api_dispatcher("POST", url, payload).json()
    group_id = format_whatsapp_group_id(res["gid"]["user"])

    variables["group_id"] = group_id

    return {"result": group_id}
