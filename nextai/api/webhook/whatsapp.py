import json
from typing import Dict

import frappe
from werkzeug.wrappers import Response

from nextai.utils import send_request

MEDIA_TYPES = ("image", "sticker", "document", "audio", "video")


def create_or_get_contact(wa_id, contact_name):
    if frappe.db.exists("Contact", {"whatsapp_id": wa_id}):
        contact_i = frappe.get_all("Contact", filters={
            "whatsapp_id": wa_id}, fields=["*"], limit_page_length=1)[0]
        contact = frappe.get_doc('Contact', contact_i["name"])
    else:
        contact = frappe.get_doc(
            {
                "doctype": "Contact",
                "first_name": contact_name,
                "whatsapp_id": wa_id,
            }
        ).insert(ignore_permissions=True)
    return contact


def process_status_update(status: Dict):
    message_id = status.get("id")
    status = status.get("status")

    frappe.db.set_value(
        "WhatsApp Message", {"id": message_id}, "status", status.title()
    )


def create_message(message: Dict, contacts: Dict = None, outgoing=False, bot=False):
    # print("create_whatsapp_message")
    message_type = message.get("type")
    # Create whatsapp contact doc if not exists
    received_from = message.get("from")
    sent_to = message.get("to")
    whatsapp_no = sent_to if outgoing else received_from

    contact_name = None
    if contacts:
        contact_name = contacts[whatsapp_no]

    if not contact_name:
        contact_name = "Unknown Number:" + whatsapp_no

    contact = create_or_get_contact(whatsapp_no, contact_name)

    message_data = {
        "doctype": "WhatsApp Message",
        "type": "Outgoing" if outgoing else "Incoming",
        "status": "Sent" if outgoing else "Received",
        "id": message.get("id"),
        "message_type": message_type.title(),
        "is_bot": True if bot else False
    }

    if outgoing:
        message_data["to"] = contact.name
    else:
        message_data["from"] = contact.name

    if message_type == "text":
        message_data["message_body"] = message.get("text").get("body")
    elif message_type in MEDIA_TYPES:
        message_data["media_id"] = message.get(message_type).get("id")
        message_data["media_mime_type"] = message.get(message_type).get("mime_type")
        message_data["media_hash"] = message.get(message_type).get("sha256")
        if message_type == "document":
            message_data["media_filename"] = message.get("document").get("filename")
            message_data["media_caption"] = message.get("document").get("caption")
    elif message_type == "interactive":
        message_data["interactive_message_data"] = json.dumps(message.get("interactive"))
    elif message_type == "button":
        message_data["interactive_message_data"] = json.dumps(message.get("button"))

    # print("message_data", json.dumps(message_data, default=str, indent=6))
    wa_message_docs = frappe.get_doc(message_data).insert(ignore_permissions=True)
    wa_message_docs.notify_update()

    wants_automatic_image_downloads = frappe.db.get_single_value("WhatsApp Settings", "automatically_download_images")
    wants_automatic_audio_downloads = frappe.db.get_single_value("WhatsApp Settings", "automatically_download_audio")
    wants_automatic_documents_downloads = frappe.db.get_single_value("WhatsApp Settings",
                                                                     "automatically_download_documents")
    wants_automatic_videos_downloads = frappe.db.get_single_value("WhatsApp Settings", "automatically_download_videos")

    if (
        message_type == "image" and wants_automatic_image_downloads
    ) or (
        message_type == "audio" and wants_automatic_audio_downloads
    ) or (
        message_type == "document" and wants_automatic_documents_downloads
    ) or (
        message_type == "video" and wants_automatic_videos_downloads
    ):
        try:
            current_user = frappe.session.user
            frappe.set_user("Administrator")
            wa_message_docs.download_media()
            frappe.set_user(current_user)
        except:
            frappe.log_error(f"Problem downloading {wa_message_docs.message_type}", frappe.get_traceback())

    return wa_message_docs


@frappe.whitelist(allow_guest=True)
def handle():
    if frappe.request.method == "GET":
        return verify_token_and_fulfill_challenge()
    try:
        form_dict = frappe.local.form_dict
        messages = form_dict["entry"][0]["changes"][0]["value"].get("messages", [])
        statuses = form_dict["entry"][0]["changes"][0]["value"].get("statuses", [])
        contacts = form_dict["entry"][0]["changes"][0]["value"].get("contacts", [])
        contacts_map = {i["wa_id"]: i["profile"]["name"] for i in contacts}

        for status in statuses:
            process_status_update(status)

        message_contact = None
        for message in messages:
            message = create_message(message, contacts_map)
            message_contact = message.get("from")

        frappe.get_doc(
            {"doctype": "Whatsapp Webhook Log", "payload": frappe.as_json(form_dict)}
        ).insert(ignore_permissions=True)

        # send to botpress
        forward_to_botpress = frappe.db.get_single_value("Whatsapp Settings", "forward_to_botpress")
        botpress_webhook_url = frappe.db.get_single_value("Whatsapp Settings", "botpress_webhook_url")
        if forward_to_botpress and botpress_webhook_url and message_contact:
            contact_doc = frappe.get_doc("Contact", message_contact)
            if not contact_doc.custom_botpress_disabled:
                # TODO: use enqueue
                send_request(botpress_webhook_url, {
                    **form_dict,
                    "contact": contact_doc.as_dict()
                }, "POST")

    except Exception:
        frappe.log_error("WhatsApp Webhook Log Error", frappe.get_traceback())


def verify_token_and_fulfill_challenge():
    meta_challenge = frappe.form_dict.get("hub.challenge")
    expected_token = frappe.db.get_single_value("Whatsapp Settings", "webhook_verify_token")

    if frappe.form_dict.get("hub.verify_token") != expected_token:
        frappe.throw("Verify token does not match")

    return Response(meta_challenge, status=200)
