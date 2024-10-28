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
    doc = frappe.new_doc("CN PW Whatsapp Message")
    doc.update(
        {
            "session": session_id,
            "user_id": user_id,
            "type": "Outgoing",
            "message_type": message_type.capitalize(),
            "mime_type": mime_type,
            "media_url": media_url,
        }
    )
    if not media_url:
        raise Exception("No file Found in this address")

    if message_type == "audio":
        if chat_type == "personal":
            user_id = format_with_variables(node_data["user_id"], variables)
            user_id = format_whatsapp_id(user_id)
            doc.update(
                {
                    "conversation_type": "Personal",
                    "user_id": user_id,
                }
            )
        elif chat_type == "group":
            group_id = format_with_variables(node_data["group_id"], variables)
            group_id = format_whatsapp_group_id(group_id)
            doc.update(
                {
                    "conversation_type": "Group",
                    "group_id": group_id,
                }
            )

        else:
            receiver_id = format_with_variables(node_data["receiver_id"], variables)

            if receiver_id.endswith("@g.us"):
                doc.update({"group_id": receiver_id, "conversation_type": "Group"})
            else:
                receiver_id = format_with_variables(node_data["receiver_id"], variables)
                receiver_id = format_whatsapp_id(receiver_id)
                doc.update(
                    {
                        "user_id": receiver_id,
                        "conversation_type": "Personal",
                    }
                )
    else:

        if chat_type == "personal":
            user_id = format_with_variables(node_data["user_id"], variables)
            user_id = format_whatsapp_id(user_id)
            doc.update(
                {
                    "conversation_type": "Personal",
                    "user_id": user_id,
                    "caption": caption,
                    "file_name": file_name,
                }
            )

        elif chat_type == "group":
            group_id = format_with_variables(node_data["group_id"], variables)
            group_id = format_whatsapp_group_id(group_id)
            doc.update(
                {
                    "conversation_type": "Group",
                    "group_id": group_id,
                    "caption": caption,
                    "file_name": file_name,
                }
            )
        else:
            receiver_id = format_with_variables(node_data["receiver_id"], variables)
            if receiver_id.endswith("@g.us"):
                doc.update(
                    {
                        "group_id": receiver_id,
                        "conversation_type": "Group",
                        "caption": caption,
                        "file_name": file_name,
                    }
                )
            else:
                doc.update(
                    {
                        "user_id": receiver_id,
                        "conversation_type": "Personal",
                        "caption": caption,
                        "file_name": file_name,
                    }
                )
    doc.before_save()
    doc.insert(ignore_permissions=True)
    doc.send()
    return {"result": message_type}
