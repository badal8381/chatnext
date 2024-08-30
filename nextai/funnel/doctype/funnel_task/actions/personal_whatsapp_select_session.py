import json

import frappe

from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)


def personal_whatsapp_select_session(action_node, variables):
    node_data = json.loads(action_node.data)

    chosen_session_id = node_data["select_session"]
    chosen_session_id = format_with_variables(chosen_session_id, variables)
    default_session_id = frappe.db.get_value("CN PW Whatsapp Session", {"default": 1})

    if not chosen_session_id and default_session_id:
        variables["session_id"] = default_session_id
    elif chosen_session_id:
        variables["session_id"] = chosen_session_id
    else:
        variables["session_id"] = None

    return {"result": default_session_id}
