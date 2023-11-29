import json
import frappe
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables
from nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message import send_message


def send_funnel_whatsapp_message(action_node, variables, message_type):
    if not variables.get("whatsapp_contact"):
        raise Exception("No WhatsApp contact found in variables")

    node_data = json.loads(action_node.data)
    file_url = node_data.get("filePath")

    if file_url:
        file_url = format_with_variables(file_url, variables)

    message_body = node_data.get("message")

    if message_body:
        message_body = format_with_variables(message_body, variables)

    if file_url:
        file_name = file_url.split("/")[-1]
        file_doc = frappe.get_doc("File", {"file_url": file_url, "file_name": file_name})
        media_image = file_doc.get_full_path()

        if not media_image:
            raise Exception(f"No image reference where found {file_url}")

    message_body = node_data.get("message")

    if message_body:
        message_body = format_with_variables(message_body, variables)

    if message_type == "Image":
        send_message(
            variables.get("whatsapp_contact"),
            message_body,
            True,
            message_type="Image",
            media_type="image",
            media_image=file_url
        )
    else:
        send_message(
            variables.get("whatsapp_contact"),
            message_body,
            True,
            message_type=message_type,
            media_type=message_type if message_type == "Document" else message_type.lower(),
            media_file=file_url
        )

    return {}


def send_audio_message_whatsapp(action_node, variables):
    return send_funnel_whatsapp_message(action_node, variables, "Audio")
