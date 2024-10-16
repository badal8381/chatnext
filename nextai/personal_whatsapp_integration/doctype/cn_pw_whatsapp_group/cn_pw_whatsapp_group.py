# Copyright (c) 2024, Hybrowlabs Technologies and contributors
# For license information, please see license.txt
import json

import frappe
import requests
from frappe.model.document import Document

from nextai.api.webhook.personal_whatsapp import save_group
from nextai.config.api import WAHA_HOST, WAHA_API_KEY
from nextai.personal_whatsapp_integration.doctype.cn_pw_whatsapp_message.cn_pw_whatsapp_message import (
    format_whatsapp_group_id,
    format_whatsapp_id,
)


class CNPWWhatsappGroup(Document):
    pass


@frappe.whitelist()
def create_whatsapp_group(group_name: str, group_members: str, session_id: str):
    url = f"{WAHA_HOST}/api/{session_id}/groups"

    participants = json.loads(group_members)

    new_participants = []
    for participant in participants:
        new_participants.append(format_whatsapp_id(participant))

    payload = json.dumps({"name": group_name, "participants": new_participants})
    headers = {
        "X-Api-Key": WAHA_API_KEY,
        "Content-Type": "application/json",
    }

    res = requests.request("POST", url, headers=headers, data=payload).json()
    group_id = format_whatsapp_group_id(res["gid"]["user"])

    if not frappe.db.exists("CN PW Whatsapp Group", {"group_id": group_id}):
        save_group(session_id, group_id)

    return {"result": group_id}
