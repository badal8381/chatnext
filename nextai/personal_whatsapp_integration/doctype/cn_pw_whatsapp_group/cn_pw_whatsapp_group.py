# Copyright (c) 2024, Hybrowlabs Technologies and contributors
# For license information, please see license.txt
import json

import frappe
from frappe.model.document import Document

from nextai.personal_whatsapp_integration.doctype.cn_pw_whatsapp_message.cn_pw_whatsapp_message import (
    format_whatsapp_group_id,
    format_whatsapp_id,
)
from nextai.personal_whatsapp_integration.doctype.utils import waha_api_dispatcher


class CNPWWhatsappGroup(Document):
    pass


@frappe.whitelist()
def create_whatsapp_group(group_name: str, group_members: str, session_id: str):
    url = f"/api/{session_id}/groups"

    participants = json.loads(group_members)

    new_participants = []
    for participant in participants:
        new_participants.append({"id": format_whatsapp_id(participant)})

    payload = json.dumps({"name": group_name, "participants": new_participants})

    response = waha_api_dispatcher("POST", url, payload).json()
    group_id = format_whatsapp_group_id(response["gid"]["user"])

    return {"result": group_id}
