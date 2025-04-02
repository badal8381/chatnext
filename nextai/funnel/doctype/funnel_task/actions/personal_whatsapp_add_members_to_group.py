import json

import frappe

from nextai.funnel.doctype.funnel_task.actions.personal_whatsapp_create_group import (
    create_participants_array,
)
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)
from nextai.personal_whatsapp_integration.doctype.cn_pw_whatsapp_message.cn_pw_whatsapp_message import (
    format_whatsapp_group_id,
)
from nextai.personal_whatsapp_integration.doctype.utils import waha_api_dispatcher


def personal_whatsapp_add_members_to_group(action_node, variables):
    node_data = json.loads(action_node.data)
    session_id = node_data["session_id"]
    group_id = format_with_variables(node_data["group_id"], variables)

    session_id = format_with_variables(session_id, variables)
    group_id = format_whatsapp_group_id(group_id)
    participants = format_with_variables(node_data["participants"], variables)
    member_list = participants.split(",") if participants else []
    participants = create_participants_array(participants)
    url = f"/api/{session_id}/groups/{group_id}/participants/add"

    payload = json.dumps({"participants": participants})

    waha_api_dispatcher("POST", url, payload).json()
    group_doc = frappe.get_doc("CN PW Chat", {"chat_id": group_id})
    for user in member_list:
        new_member = group_doc.append("members", {})
        new_member.user = user
    group_doc.save()
    frappe.db.commit()

    return {"result": node_data}
