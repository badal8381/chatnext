import datetime
import json
import uuid

import frappe
from nextai.core_handshake import is_chatbot_enabled, send_authorized_core_request
from nextai.utils import send_core_request


# TODO: check and remove or fix this file

# TODO: validate this - invalid function
def core_request():
    user_id = frappe.session.user
    # get chatnext field from user doctype
    user = frappe.get_doc("User", user_id)
    if not is_chatbot_enabled():
        return False
    if user.chatnext_api_key and user.chatnext_api_secret:
        return True
    return False


# check if chatnext core has access to chatnext
@frappe.whitelist()
def validate_core_access():
    pass


# check if chatnext core has access to chatnext
@frappe.whitelist()
def validate():
    user_id = frappe.session.user
    first_record = frappe.get_all("OAuth Client", {"app_name": "ChatNext"})
    client = frappe.get_doc("OAuth Client", first_record[0].name)
    if not client:
        frappe.throw("Client Not Present")
    host = frappe.get_site_config().get("host_name")
    payload = json.dumps(
        {
            "site_url": host or "http://core.localhost:8000",
            "user_id": user_id,
            "scopes": client.scopes,
        }
    )
    response = send_core_request(
        payload, "GET", "chatnext_core.chatnext_handshake.validate_chatnext_token"
    )
    if not response.json().get("message"):
        frappe.throw(response.json())
    return response.json().get("message")


@frappe.whitelist(methods=["POST"])
def ocr_bot_request(file, doc_name):
    fields = frappe.get_meta(doc_name).fields
    meta = [
        f"{d.fieldname} {'(mandatory)' if d.reqd is True or d.reqd == 1 else ''}"
        + (
            " value one of ({})".format(d.options.replace("\n", ","))
            if d.fieldtype == "Select"
            else ""
        )
        for d in fields
        if (
                d.fieldtype
                not in [
                    "Section Break",
                    "Column Break",
                    "Read Only",
                    "Tab Break",
                    "Button",
                    "Link",
                ]
        )
    ]

    payload_image = {
        "document_image_base64": file,
    }

    headers = {
        "Content-Type": "application/json",
    }
    ocr_res = send_authorized_core_request(
        payload_image,
        "POST",
        "chatnext_core.clients.ocr_client.file_to_ocr",
        headers,
    ).json()

    payload_doc = {
        "data": ocr_res["message"],
        "document_meta": ", ".join(meta),
        "doctype": doc_name,
    }

    return send_authorized_core_request(
        payload_doc,
        "POST",
        "chatnext_core.clients.ai_client.create_doctype",
        headers,
    ).json()


@frappe.whitelist()
def bot_response(**kwargs):
    current_time = datetime.datetime.utcnow().isoformat() + "Z"
    id = str(uuid.uuid4())
    session = kwargs.get("session")
    message = kwargs.get("message")
    channel = kwargs.get("user_id")

    doc = frappe.get_doc(
        {
            "doctype": "Chatnext Conversation",
            "id": id,
            "sender": "BOT",
            "created_at": current_time,
            "channel": channel,
            "message": message,
            "session": session,
        }
    )
    doc.insert(ignore_permissions=True)
    doc.reload()

    payload_data = {"message": message, "id": id}

    frappe.publish_realtime(
        event="BOT_RESPONSE",
        message=json.dumps(payload_data, default=str),
        user=frappe.session.user,
    )


# TODO: check and remove this function
@frappe.whitelist()
def bot_reply(**kwargs):
    id = kwargs.get("id")
    sender = kwargs.get("sender")
    message = kwargs.get("message")
    created_at = kwargs.get("created_at")
    session = kwargs.get("session")

    user_id = frappe.session.user
    common_data = {
        "channel": user_id,
        "message": message,
        "session": session,
    }

    host = frappe.get_site_config().get("host_name")
    payload = json.dumps({"site_url": host or "http://127.0.0.1:8000", **common_data})

    # TODO: validate this - invalid function call and usage
    bot_acknowledgement = core_request()

    if (
            "status" in bot_acknowledgement["message"]
            and bot_acknowledgement["message"]["status"] == "OK"
    ):
        doc = frappe.get_doc(
            {
                "doctype": "Chatnext Conversation",
                "id": id,
                "sender": sender,
                "created_at": created_at,
                **common_data,
            }
        )
        doc.insert(ignore_permissions=True)
        doc.reload()
        return {"success": True, "status": "OK"}

    raise Exception("Unable to connect chatnext bot.")
