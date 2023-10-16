import frappe
from werkzeug.wrappers import Response

from nextai.utils import send_request
from nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message import (
    create_whatsapp_message,
    process_status_update,
)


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
            message = create_whatsapp_message(message, contacts_map)
            message_contact = message.get("from")

        frappe.get_doc(
            {"doctype": "Whatsapp Webhook Log", "payload": frappe.as_json(form_dict)}
        ).insert(ignore_permissions=True)

        # send to botpress
        forward_to_botpress = frappe.db.get_single_value("Whatsapp Settings", "forward_to_botpress")
        botpress_webhook_url = frappe.db.get_single_value("Whatsapp Settings", "botpress_webhook_url")
        if forward_to_botpress and botpress_webhook_url:
            if message_contact:
                contact_doc = frappe.get_doc("Contact", message_contact)
                # TODO: use enqueue
                send_request(botpress_webhook_url, {
                    **form_dict,
                    "contact": contact_doc.as_dict()
                }, "POST")
            else:
                # TODO: use enqueue
                send_request(botpress_webhook_url, form_dict, "POST")

    except Exception:
        frappe.log_error("WhatsApp Webhook Log Error", frappe.get_traceback())
        frappe.throw("Something went wrong")


def verify_token_and_fulfill_challenge():
    meta_challenge = frappe.form_dict.get("hub.challenge")
    expected_token = frappe.db.get_single_value("Whatsapp Settings", "webhook_verify_token")

    if frappe.form_dict.get("hub.verify_token") != expected_token:
        frappe.throw("Verify token does not match")

    return Response(meta_challenge, status=200)
