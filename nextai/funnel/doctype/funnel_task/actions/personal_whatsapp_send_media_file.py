import json
import mimetypes

import frappe

from nextai.config.api import HOST_NAME
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)
from nextai.personal_whatsapp_integration.doctype.cn_pw_whatsapp_message.cn_pw_whatsapp_message import (
    format_whatsapp_id,
    format_whatsapp_group_id,
)


def personal_whatsapp_send_media_file(action_node, variables):
    node_data = json.loads(action_node.data)

    chat_type = node_data["chatType"]
    session_id = node_data["session_id"]
    file_path = node_data["media_file_path"]
    message_type = node_data["messageType"]
    file_name = node_data.get("file_name", "")
    caption = node_data.get("caption", "")

    file_name = format_with_variables(file_name, variables)
    caption = format_with_variables(caption, variables)
    session_id = format_with_variables(session_id, variables)
    file_path = format_with_variables(file_path, variables)

    if frappe.db.exists("File", {"file_url": file_path}):
        file_doc = frappe.get_doc("File", {"file_url": file_path})
    else:
        file_doc = frappe.get_doc("File", {"file_url": file_path}).insert(
            ignore_permissions=True
        )

    media_url = f"{HOST_NAME}{file_doc.file_url}"

    mime_type = mimetypes.guess_type(file_doc.file_url)[0]
    user_id = frappe.db.get_value(
        "CN PW Whatsapp Session", {"session_id": session_id}, "user_id"
    )
    if not media_url:
        raise Exception("No file Found in this address")

    if message_type == "audio":
        if chat_type == "personal":
            user_id = format_with_variables(node_data["user_id"], variables)
            user_id = format_whatsapp_id(user_id)
            data = {
                "session": session_id,
                "user_id": user_id,
                "type": "Outgoing",
                "conversation_type": "Personal",
                "message_type": message_type.capitalize(),
                "mime_type": mime_type,
                "media_url": media_url,
            }

        else:
            group_id = format_with_variables(node_data["group_id"], variables)
            group_id = format_whatsapp_group_id(group_id)
            data = {
                "session": session_id,
                "group_id": group_id,
                "user_id": user_id,
                "type": "Outgoing",
                "conversation_type": "Group",
                "message_type": message_type.capitalize(),
                "mime_type": mime_type,
                "media_url": media_url,
            }
    else:

        if chat_type == "personal":
            user_id = format_with_variables(node_data["user_id"], variables)
            user_id = format_whatsapp_id(user_id)
            data = {
                "session": session_id,
                "file_name": file_name,
                "user_id": user_id,
                "type": "Outgoing",
                "conversation_type": "Personal",
                "message_type": message_type.capitalize(),
                "caption": caption,
                "mime_type": mime_type,
                "media_url": media_url,
            }

        else:
            group_id = format_with_variables(node_data["group_id"], variables)
            group_id = format_whatsapp_group_id(group_id)
            data = {
                "session": session_id,
                "file_name": file_name,
                "group_id": group_id,
                "user_id": user_id,
                "type": "Outgoing",
                "conversation_type": "Group",
                "message_type": message_type.capitalize(),
                "caption": caption,
                "mime_type": mime_type,
                "media_url": media_url,
            }

    doc = frappe.new_doc("CN PW Whatsapp Message")
    doc.update(data)
    doc.before_save()
    doc.send()
    doc.insert(ignore_permissions=True)
    return {"result": message_type}
