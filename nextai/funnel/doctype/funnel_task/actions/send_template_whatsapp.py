import json
import re

import frappe
from nextai.api.webhook.whatsapp import create_or_get_contact
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables
from nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message import send_templated_message


def send_template_whatsapp(action_node, variables):
    node_data = json.loads(action_node.data)

    whatsapp_template_parameters = []
    for parameter in node_data.get("whatsapp_template_parameters") or []:
        formatted_parameter = format_with_variables(parameter["parameter"], variables)
        whatsapp_template_parameters.append(formatted_parameter)

    template_data = []
    for parameter in whatsapp_template_parameters:
        template_data.append(
            {
                "type": "text",
                "text": str(parameter or "")
            }
        )

    template = node_data["whatsapp_template"]
    whatsapp_id = node_data["whatsapp_id"]

    # Process file attachment if provided
    media_file = None
    media_type = None
    file_name = None

    attachment_file = node_data.get("attachment_file")
    if attachment_file:
        attachment_file = format_with_variables(attachment_file, variables)

        if attachment_file:
            # attachment_file can be either a file ID/name or a file path

            # First check if it's a file ID/name (no slashes in the value)
            if "/" not in attachment_file:
                # Check if file exists in database by name
                if frappe.db.exists("File", attachment_file):
                    file_doc = frappe.get_doc("File", attachment_file)
                    media_file = file_doc.get("file_url")
                    file_name = file_doc.get("file_name")
                else:
                    # Treat as direct file reference
                    media_file = attachment_file
                    file_name = attachment_file
            else:
                # It's a file path - check if exists by file_url
                file_doc_name = frappe.db.exists("File", {"file_url": attachment_file})
                if file_doc_name:
                    file_doc = frappe.get_doc("File", file_doc_name)
                    media_file = file_doc.get("file_url")
                    file_name = file_doc.get("file_name")
                else:
                    # Use the path directly
                    media_file = attachment_file
                    file_name = attachment_file.split("/")[-1]

            # Determine media type based on file extension (must match MEDIA_TYPES)
            if file_name:
                file_ext = file_name.split('.')[-1].lower() if '.' in file_name else ''

                if file_ext in ['jpg', 'jpeg', 'png', 'gif', 'webp']:
                    media_type = 'image'  # matches MEDIA_TYPES
                elif file_ext in ['mp4', 'avi', 'mov', 'wmv', 'flv', 'mkv']:
                    media_type = 'video'  # matches MEDIA_TYPES
                elif file_ext in ['mp3', 'wav', 'ogg', 'm4a', 'aac']:
                    media_type = 'audio'  # matches MEDIA_TYPES
                else:
                    # Everything else is document (matches MEDIA_TYPES)
                    media_type = 'document'

    if whatsapp_id:
        whatsapp_id = format_with_variables(whatsapp_id, variables)
        whatsapp = str(whatsapp_id).strip()

        if whatsapp.startswith("+"):
            whatsapp = whatsapp[1:]

        if not re.compile("^([0-9]*)$").match(whatsapp):
            raise Exception("Invalid whatsapp id (contains non-numeric characters):" + whatsapp)
        elif len(whatsapp) < 10:
            raise Exception('Invalid whatsapp id (length less than 10):' + whatsapp)
        elif len(whatsapp) > 12:
            raise Exception('Invalid whatsapp id (length greater than 12):' + whatsapp)
        else:
            if len(whatsapp) == 10:
                whatsapp = "91" + whatsapp

            contact = create_or_get_contact(whatsapp, whatsapp)

            # Send templated message with or without media
            if media_file:
                # Capitalize message_type for proper display (Image, Video, Document, Audio)
                display_message_type = media_type.capitalize() if media_type else "Text"
                message = send_templated_message(
                    contact.name,
                    template,
                    json.dumps(template_data),
                    message_type=display_message_type,
                    media_file=media_file,
                    media_type=media_type,
                    media_filename=file_name,
                )
            else:
                message = send_templated_message(contact.name, template, json.dumps(template_data))

            variables["sent_templated_message"] = message.as_dict()
            if not variables.get("contact_name"):
                variables["contact_name"] = contact.name
    else:
        raise Exception("No whatsapp id found")
    return {
        'result': {
            "a": attachment_file,
            "b": [
                media_file,
                media_type,
                file_name,
            ]
        }
    }
