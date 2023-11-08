# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import json
import mimetypes
from datetime import datetime
from functools import lru_cache
from typing import Dict
from nextai.utils import get_host_with_protocol
import frappe
import requests
from frappe.core.api.file import create_new_folder
from frappe.model.document import Document
from frappe.utils import now
from frappe.utils.file_manager import save_file
import io
MEDIA_TYPES = ("image", "sticker", "Document", "audio", "video")
MESSAGE_TYPES = ("image", "sticker", "Document", "audio",
                 "video", "button", "interactive")


class WhatsAppMessage(Document):
    def validate(self):
        self.validate_image_attachment()

        if self.message_type == "Audio" and self.media_file:
            self.preview_html = f"""
				<audio controls>
					<source src="{self.media_file}" type="{self.media_mime_type}">
					Your browser does not support the audio element.
				</audio>
			"""

        if self.message_type == "Video" and self.media_file:
            self.preview_html = f"""
				<video controls>
					<source src="{self.media_file}" type="{self.media_mime_type}">
					Your browser does not support the video element.
				</video>
			"""

    def validate_image_attachment(self):
        if self.media_image:
            self.media_file = self.media_image

        if self.media_file and self.message_type == "Image":
            self.media_image = self.media_file

    # preferred using overwrite instead of uploading media to whatsapp and generating id as it will save bandwidth
    def send_templated_message(self, host_overwrite: str = None):
        if not self.template:
            frappe.throw(
                "Template Name (`template`) is required for templated message.")

        access_token = frappe.utils.password.get_decrypted_password(
            "Whatsapp Settings", "Whatsapp Settings", "access_token"
        )
        api_base = "https://graph.facebook.com/v17.0"
        phone_number_id = frappe.db.get_single_value(
            "Whatsapp Settings", "phone_number_id")

        endpoint = f"{api_base}/{phone_number_id}/messages"

        template = frappe.get_doc("WhatsApp Template", self.template)
        language_code = template.language_code

        template_data = json.loads(self.template_data or "[]") or []

        request_data = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": frappe.get_value('Contact', self.to, 'whatsapp_id'),
            "type": "template",
            "template": {
                "name": self.template,
                "language": {
                    "code": language_code or "en"
                },
                "components": [
                    {
                        "type": "body",
                        "parameters": template_data
                    }
                ]
            }
        }
        if self.message_type == "Document" and self.is_template:
            current_url = host_overwrite or get_host_with_protocol()

            parts = self.media_file.split("/")
            if len(parts) >= 2:
                file_name = parts[2]

            updated_header = {
                "type": "header",
                "parameters": [
                    {
                        "type": "document",
                        "document": {
                            "link": f"{current_url}{self.media_file}",
                            "filename": file_name
                        }
                    }
                ]
            }
            request_data["template"]["components"].insert(0, updated_header)

        if template.category == "AUTHENTICATION" and template_data:
            otp = template_data[0]['text']
            data = {
                "type": "BUTTON",
                "sub_type": "url",
                "index": 0,
                "parameters": [{"type": "text", "text": otp}],
            }
            request_data["template"]['components'].append(data)

        response = requests.post(
            endpoint,
            json=request_data,
            headers={
                "Authorization": "Bearer " + access_token,
                "Content-Type": "application/json",
            },
        )

        if response.ok:
            self.id = response.json().get("messages")[0]["id"]
            self.status = "Sent"
            self.send_error = ''
            self.save(ignore_permissions=True)
            return response.json()
        else:
            if (response.json().get("error").get("message")):
                self.send_error = response.json().get("error").get("message")
                self.save(ignore_permissions=True)
            if response.json().get("error").get("message") == "(#131030) Recipient phone number not in allowed list":
                contact_person = frappe.get_doc("Contact", self.to)
                contact_person.mark_whatsapp_unregistered()
            return response.json().get("error").get("message")

    @frappe.whitelist()
    def send(self) -> Dict:
        if not self.to:
            frappe.throw("Recepient (`to`) is required to send message.")

        if self.is_template:
            return self.send_templated_message()

        access_token = frappe.utils.password.get_decrypted_password(
            "Whatsapp Settings", "Whatsapp Settings", "access_token"
        )
        api_base = "https://graph.facebook.com/v13.0"
        phone_number_id = frappe.db.get_single_value(
            "Whatsapp Settings", "phone_number_id")

        endpoint = f"{api_base}/{phone_number_id}/messages"

        response_data = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": frappe.get_value('Contact', self.to, 'whatsapp_id'),
            "type": self.message_type.lower(),
        }

        if self.message_type == "Text":
            response_data["text"] = {
                "preview_url": False, "body": self.message_body}

        if self.message_type in ("Audio", "Image", "Video", "Document"):
            if not self.media_id:
                frappe.throw(
                    "Please attach and upload the media before sending this message.")

            response_data[self.message_type.lower()] = {
                "id": self.media_id,
            }

            if self.message_type == "Document":
                response_data[self.message_type.lower(
                )]["filename"] = self.media_filename
                response_data[self.message_type.lower(
                )]["caption"] = self.media_caption

        response = requests.post(
            endpoint,
            json=response_data,
            headers={
                "Authorization": "Bearer " + access_token,
                "Content-Type": "application/json",
            },
        )

        if response.ok:
            self.id = response.json().get("messages")[0]["id"]
            self.status = "Sent"
            self.send_error = ''
            self.save(ignore_permissions=True)
            return response.json()
        else:
            if (response.json().get("error").get("message")):
                self.send_error = response.json().get("error").get("message")
                self.save(ignore_permissions=True)
            if response.json().get("error").get("message") == "(#131030) Recipient phone number not in allowed list":
                contact_person = frappe.get_doc("Contact", self.to)
                contact_person.mark_whatsapp_unregistered()
            return response.json().get("error").get("message")
            # frappe.throw(response.json().get("error").get("message"))

    @frappe.whitelist()
    def download_media(self) -> Dict:
        url = self.get_media_url()
        access_token = self.get_access_token()
        response = requests.get(
            url,
            headers={
                "Authorization": "Bearer " + access_token,
            },
        )

        file_name = get_media_extention(
            self, response.headers.get("Content-Type"))
        file_doc = frappe.get_doc(
            {
                "doctype": "File",
                "file_name": file_name,
                "content": response.content,
                "attached_to_doctype": "WhatsApp Message",
                "attached_to_name": self.name,
                "attached_to_field": "media_file",
            }
        ).insert(ignore_permissions=True)

        self.set("media_file", file_doc.file_url)

        # Will be used to display image preview
        if self.message_type == "Image":
            self.set("media_image", file_doc.file_url)

        self.save()

        return file_doc.as_dict()

    def get_media_url(self) -> str:
        if not self.media_id:
            frappe.throw("`media_id` is missing.")

        api_base = "https://graph.facebook.com/v13.0"
        access_token = self.get_access_token()
        response = requests.get(
            f"{api_base}/{self.media_id}",
            headers={
                "Authorization": "Bearer " + access_token,
            },
        )

        if not response.ok:
            frappe.throw("Error fetching media URL")

        return response.json().get("url")

    @lru_cache
    def get_access_token(self) -> str:
        return frappe.utils.password.get_decrypted_password(
            "WhatsApp Settings", "WhatsApp Settings", "access_token"
        )

    @frappe.whitelist()
    def upload_media(self):
        if not self.media_file:
            frappe.throw("`media_file` is required to upload media.")

        media_file_path = frappe.get_doc(
            "File", {"file_url": self.media_file}
        ).get_full_path()
        access_token = self.get_access_token()
        api_base = "https://graph.facebook.com/v13.0"
        phone_number_id = frappe.db.get_single_value(
            "WhatsApp Settings", "phone_number_id")

        if not self.media_mime_type:
            self.media_mime_type = mimetypes.guess_type(self.media_file)[0]

        # Way to send multi-part form data
        # Ref: https://stackoverflow.com/a/35974071
        form_data = {
            "file": (
                "file",
                open(media_file_path, "rb"),
                self.media_mime_type,
            ),
            "messaging_product": (None, "whatsapp"),
            "type": (None, self.media_mime_type),
        }
        response = requests.post(
            f"{api_base}/{phone_number_id}/media",
            files=form_data,
            headers={
                "Authorization": "Bearer " + access_token,
            },
        )

        if response.ok:
            self.media_id = response.json().get("id")
            self.media_uploaded = True
            self.save(ignore_permissions=True)
        else:
            frappe.throw(response.json().get("error").get("message"))

    @frappe.whitelist()
    def mark_as_seen(self):
        if self.type != "Incoming":
            frappe.throw("Only incoming messages can be marked as seen.")

        phone_number_id = frappe.db.get_single_value(
            "WhatsApp Settings", "phone_number_id")
        endpoint = f"https://graph.facebook.com/v13.0/{phone_number_id}/messages"
        access_token = self.get_access_token()

        response = requests.post(
            endpoint,
            json={"messaging_product": "whatsapp",
                  "status": "read", "message_id": self.id},
            headers={
                "Authorization": "Bearer " + access_token,
                "Content-Type": "application/json",
            },
        )

        if response.ok:
            self.status = "Marked As Seen"
            self.save()
        else:
            frappe.throw(response.json().get("error").get("message"))

    def after_insert(self):
        # if self.type == "Incoming":
        #     user_list = [
        #         i.get("email")
        #         for i in
        #         frappe.db.get_list("User", {"user_type": "System User"}, ["email", "name"], ignore_permissions=True)
        #         if i.get("name") != "Administrator"
        #     ]
        #
        #     user_list.append("Administrator")
        #     subject = f"Message From <b>{self.get('from')}</b>"
        #     context = self.message_body
        #     create_system_notification(self, subject, context, user_list)
        contact_id = self.get('from') or self.get('to')
        if contact_id:
            contact = frappe.get_doc("Contact", contact_id)
            contact.last_interacted = self.creation
            if self.type == "Incoming":
                contact.last_whatsapp_message_received = self.creation
                subject = f"Message From <b>{self.get('from')}</b>"
                notify_to_assignees(
                    contact_id, subject, self.get("message_body"), self.doctype, self.name)
            else:
                contact.last_whatsapp_message_sent = self.creation
            contact.save(ignore_permissions=True)

    def before_insert(self):
        if self.is_template:
            doc = frappe.get_doc("WhatsApp Template", self.template)

            actual_message = doc.template
            data = json.loads(self.template_data)
            if data:
                for item in data:
                    placeholder = "{{" + str(data.index(item) + 1) + "}}"
                    actual_message = actual_message.replace(
                        placeholder, item["text"])

            self.message_body = actual_message
        try:
            if self.message_type == "Button":
                data = json.loads(self.interactive_message_data)
                self.message_body = data["text"]
            if self.message_type == "Interactive":
                data = json.loads(self.interactive_message_data)
                if data.get("list_reply") and data["list_reply"].get("title"):
                    self.message_body = data["list_reply"]["title"]
                elif data.get("body") and data["body"].get("text"):
                    self.message_body = data["body"]["text"]
        except:
            pass

    def on_update(self):
        user_id = self.get('from') or self.get('to')
        if not user_id:
            return

        contact = frappe.get_doc("Contact", user_id)

        if self.type == "Incoming" and (
                self.status == "Read" or self.status == "Marked As Seen" or self.status == "Received"):
            contact.whatsapp_unread_count = frappe.db.count("WhatsApp Message",
                                                            {"from": self.get('from'), "status": "Received"})
            contact.save(ignore_permissions=True)

        # for fetching after save
        previous = self._doc_before_save
        if not previous:
            if self.type == "Incoming":
                frappe.publish_realtime('NEW_MESSAGE_RECEIVED', {
                    'user': self.get('from'), 'type': self.get('type')})
        else:
            if self.type == "Incoming":
                frappe.publish_realtime(
                    'MESSAGE_UPDATED', {'user': self.get('from'), 'type': self.get('type')})

        if self.link_doctype and self.link_doctype_name:
            original_doc = self.get_doc_before_save()
            if original_doc.link_doctype_name != self.link_doctype_name:
                comment = f"""
                <div style="padding:8px; background:white; border-radius:8px; border:1px solid #EEEEEE;">
                <div style="display:flex; align-items:flex-start;">
                    {
                '<img style="margin-top:3px;"  src="/assets/nextai/assets/icons/Whatsapp_o.svg" alt="whatsapp-icon"/>' if self.type == "Incoming" else '<img  style="margin-top:3px;" src="/assets/nextai/assets/icons/Whatsapp_g.svg" alt="whatsapp-icon"/>'
                }
                <p style="color:{'orange' if self.type == "Incoming" else 'green'}; margin-bottom:4px;margin-left:4px;">Whatsapp Message {f'Received From {user_id}' if self.type == "Incoming" else 'sent'}:</p>
                </div>
                <p style="margin-bottom:0px;">{self.message_body}</p>
                </div>
                """
                update_comment(self.link_doctype,
                               self.link_doctype_name, comment)


def create_system_notification(self, subject, context, recipients):
    try:
        if not recipients:
            return
        # frappe.local.login_manager.login_as("Administrator")
        notification_doc = {
            "type": "Alert",
            "document_type": self.doctype,
            "document_name": self.name,
            "subject": subject,
            "from_user": "Administrator",
            "email_content": context
        }
        for user in recipients:
            notification = frappe.new_doc("Notification Log")
            notification.update(notification_doc)

            notification.for_user = user
            if (
                notification.for_user != notification.from_user
                or notification_doc.get('type') == "Energy Point"
                or notification_doc.get('type') == "Alert"
            ):
                notification.insert(ignore_permissions=True)
    # frappe.local.login_manager.login_as(frappe.session.user)
    except Exception as e:
        frappe.logger('utils').exception(e)
        return


@frappe.whitelist()
def create_whatsapp_message(message: Dict, contacts: Dict = None, outgoing=False, bot=False) -> WhatsAppMessage:
    # print("create_whatsapp_message")
    message_type = message.get("type")
    # Create whatsapp contact doc if not exists
    received_from = message.get("from")
    sent_to = message.get("to")
    whatsapp_no = sent_to if outgoing else received_from
    # print("create_whatsapp_message", message, outgoing, bot)
    # print("contacts", contacts)

    contact_name = None
    if contacts:
        contact_name = contacts[whatsapp_no]

    if not contact_name:
        contact_name = "Unknown Number:" + whatsapp_no

    if not frappe.db.exists("Contact", {"whatsapp_id": whatsapp_no}):
        contact = frappe.get_doc(
            {
                "doctype": "Contact",
                "first_name": contact_name,
                "whatsapp_id": whatsapp_no,
            }
        ).insert(ignore_permissions=True)
    else:
        contact_i = frappe.get_all("Contact", filters={
            "whatsapp_id": whatsapp_no}, fields=["*"], limit_page_length=1)[0]
        contact = frappe.get_doc('Contact', contact_i["name"])

    message_data = frappe._dict(
        {
            "doctype": "WhatsApp Message",
            "type": "Outgoing" if outgoing else "Incoming",
            "status": "Sent" if outgoing else "Received",
            "id": message.get("id"),
            "message_type": message_type.title(),
            "is_bot": True if bot else False
        }
    )

    if outgoing:
        message_data["to"] = contact.name
    else:
        message_data["from"] = contact.name

    # print(message_data)

    if message_type == "text":
        message_data["message_body"] = message.get("text").get("body")
    elif message_type in MESSAGE_TYPES:
        message_data["media_id"] = message.get(message_type).get("id")
        message_data["media_mime_type"] = message.get(
            message_type).get("mime_type")
        message_data["media_hash"] = message.get(message_type).get("sha256")

    if message_type == "document":
        message_data["media_filename"] = message.get(
            "document").get("filename")
        message_data["media_caption"] = message.get("document").get("caption")

    try:
        if message_type == "interactive":
            message_data["interactive_message_data"] = json.dumps(
                message.get("interactive"))

        if message_type == "button":
            message_data["interactive_message_data"] = json.dumps(
                message.get("button"))
    except:
        pass

    # print("message_data", json.dumps(message_data, default=str, indent=6))
    message_doc = frappe.get_doc(message_data).insert(ignore_permissions=True)
    message_doc.notify_update()

    wants_automatic_image_downloads = frappe.db.get_single_value(
        "WhatsApp Settings", "automatically_download_images"
    )

    wants_automatic_audio_downloads = frappe.db.get_single_value(
        "WhatsApp Settings", "automatically_download_audio"
    )

    if (message_doc.message_type == "Image" and wants_automatic_image_downloads) or (
        message_doc.message_type == "Audio" and wants_automatic_audio_downloads
    ):
        try:
            current_user = frappe.session.user
            frappe.set_user("Administrator")
            message_doc.download_media()
            frappe.set_user(current_user)
        except:
            frappe.log_error(
                f"Problem downloading {message_doc.message_type}", frappe.get_traceback(
                )
            )

    return message_doc


def process_status_update(status: Dict):
    message_id = status.get("id")
    status = status.get("status")

    frappe.db.set_value(
        "WhatsApp Message", {"id": message_id}, "status", status.title()

    )


def get_media_extention(message_doc: WhatsAppMessage, content_type: str) -> str:
    return message_doc.media_filename or (
        "attachment_." + content_type.split(";")[0].split("/")[1]
    )


@frappe.whitelist()
def send_templated_message(contact_name: str, template_name: str, template_data: str, message_type: str = "Text",
                           media_file: str = None, media_type: str = None, media_mime_type: str = None,
                           media_caption: str = None, media_filename: str = None, link_doctype: str = None,
                           link_doctype_name: str = None):
    # Parameter Validation
    if not contact_name or not template_name or not template_data:
        raise ValueError(
            "Contact name, template name, and template data are required.")

    contact = frappe.get_doc("Contact", contact_name)

    if not contact.whatsapp_id:
        raise ValueError("Contact does not have a WhatsApp ID.")

    return send_message(contact_name, "", has_media=bool(media_file), template_name=template_name,
                        template_data=template_data,
                        media_type=media_type, media_mime_type=media_mime_type, media_file=media_file,
                        media_caption=media_caption,
                        media_filename=media_filename, message_type=message_type, link_doctype=link_doctype,
                        link_doctype_name=link_doctype_name)


def send_message(conatct_name: str, message_body: str, has_media: bool = False, media_file: str = None,
                 media_type: str = None, media_mime_type: str = None, media_caption: str = None,
                 media_filename: str = None, template_name: str = None, template_data: str = None,
                 message_type: str = None, link_doctype: str = None, link_doctype_name: str = None):
    contact = frappe.get_doc("Contact", conatct_name)

    if not contact.whatsapp_id:
        frappe.throw("Contact does not have a WhatsApp ID.")

    if has_media:
        if not media_file:
            frappe.throw("Media file is required to send media message.")

        if media_type not in MEDIA_TYPES:
            frappe.throw(
                f"Media type should be one of {', '.join(MEDIA_TYPES)}")

        if not media_mime_type:
            media_mime_type = mimetypes.guess_type(media_file)[0]

        if not media_filename:
            media_filename = media_file.split("/")[-1]
        wa_message = {
            "doctype": "WhatsApp Message",
            "type": "Outgoing",
            "message_type": message_type if message_type else "Text" if not has_media else media_type,
            "to": conatct_name,
            "message_body": message_body,
            "media_file": media_file,
            "media_mime_type": media_mime_type,
            "media_caption": media_caption,
            "media_filename": media_filename,
        }
        if template_name and template_data:
            wa_message["is_template"] = True
            wa_message["template_data"] = json.loads(json.dumps(template_data))
            wa_message["template"] = template_name

        if link_doctype:
            wa_message["link_doctype"] = link_doctype

        message = frappe.get_doc(json.loads(json.dumps(wa_message)))
        message.upload_media()

    else:
        wa_message = {
            "doctype": "WhatsApp Message",
            "type": "Outgoing",
            "message_type": "Text",
            "to": conatct_name,
            "message_body": message_body,
        }
        if template_name and template_data:
            wa_message["is_template"] = True
            wa_message["template_data"] = json.loads(json.dumps(template_data))
            wa_message["template"] = template_name

        message = frappe.get_doc(wa_message)

    if message.link_doctype and link_doctype_name:
        message.link_doctype_name = link_doctype_name
    # print(f"msg :- ", json.dumps(message.as_dict(), default=str, indent=6))
    message.save(ignore_permissions=True)
    # print("saved")
    message.send()
    # print("sent")
    return message

@frappe.whitelist()
def update_comment(doctype, docname, comment):
    doc = frappe.get_doc(doctype, docname)
    new_doc_comment = doc.add_comment('Attachment', comment)
    doc.save(ignore_permissions=True)

@frappe.whitelist()
def create_communication_video(video_link, reference_doctype, reference_docname):
    communication_video = frappe.get_doc({
        'doctype': 'Communication Video',
        'video_link': video_link,
        'reference_doctype': reference_doctype,
        'reference_docname': reference_docname,
    })
    communication_video.insert()
    frappe.db.commit()
    return communication_video.name    


def send_print(doctype: str, docname: str, contact_name: str, format: str, template_name: str = None,
               template_data: str = None):
    doc = frappe.get_doc(doctype, docname)

    doctype_folder = create_folder(doctype, "Home")

    html = frappe.get_print(doctype, docname, format)
    pdf_data = frappe.utils.pdf.get_pdf(html)

    file_name = "{to_name}.pdf".format(to_name=docname.replace("/", "-"))

    pdf_url = save_file(file_name, pdf_data, doctype, docname,
                        folder=doctype_folder, is_private=0)
    if template_name and template_data:
        message_type = "Document"
        send_templated_message(contact_name=contact_name, media_file=pdf_url.file_url, template_name=template_name,
                               template_data=template_data, media_mime_type="application/pdf", media_filename=file_name,
                               message_type=message_type, media_caption=file_name, media_type=message_type,
                               link_doctype=doctype, link_doctype_name=docname)
    else:
        send_message(contact_name, "", True, pdf_url.file_url, "Document", "application/pdf", file_name, file_name,
                     template_name=template_name, template_data=template_data)


def create_folder(folder, parent):
    """Make sure the folder exists and return it's name."""
    new_folder_name = "/".join([parent, folder])

    if not frappe.db.exists("File", new_folder_name):
        create_new_folder(folder, parent)

    return new_folder_name


def send_scheduled_messages():
    doc_type = 'WhatsApp Message'
    messages = frappe.get_all(doc_type, filters={"status": "Scheduled"})
    current = now()
    current_datetime = datetime.strptime(current, '%Y-%m-%d %H:%M:%S.%f')

    if len(messages):
        for message in messages:
            message_obj = frappe.get_doc(doc_type, message.name)
            if message_obj.scheduled_at < current_datetime:
                message_obj.status = "Pending"
                message_obj.save(ignore_permissions=True)
                message_obj.send()


# nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message.test_whatsapp_message
@frappe.whitelist()
def send_doctype_print(doctype, doctype_name, contact_name, print_format, template_name: str = None,
                       template_data: str = None):
    send_print(doctype, doctype_name, contact_name, print_format, template_name=template_name,
               template_data=template_data)
    return "done"


def create_notification_for_users(assignee_list, subject, message_body, from_user, doctype, docname):
    notification_obj = {
        "type": "Alert",
        "subject": {subject},
        "message": message_body,
        "from_user": from_user,
        "document_type": doctype,
        "document_name": docname,
        "seen": 0
    }
    for user in assignee_list:
        notification = frappe.new_doc("Notification Log")
        notification.update(notification_obj)
        notification.for_user = user
        notification.insert(ignore_permissions=True)


def notify_to_assignees(contact_id: str, subject: str, message_body: str, doctype: str, docname: str):
    assignees = frappe.get_all('ToDo', filters={
        'reference_type': "Contact", 'reference_name': contact_id, 'status':  'Open'}, fields=['allocated_to'])
    assignee_list = [assignee.allocated_to for assignee in assignees] or []
    from_user = frappe.session.user

    frappe.enqueue("nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message.create_notification_for_users", assignee_list=assignee_list,
                   subject=subject, message_body=message_body, from_user=from_user, doctype=doctype, docname=docname)

@frappe.whitelist()
def link_whatsapp_message():
    json_data = json.loads(frappe.request.data)
    data = json_data.get('data')
    message_id = json_data.get("message")
    whatsapp_message = frappe.get_doc("WhatsApp Message",message_id)
    comment = f"""
                <div style="padding:8px; background:white; border-radius:8px; border:1px solid #EEEEEE;">
                <div style="display:flex; align-items:flex-start;">
                    {
                '<img  style="margin-top:3px;" src="/assets/nextai/assets/icons/Whatsapp_g.svg" alt="whatsapp-icon"/>'
                }
                <p style="color:'green'; margin-bottom:4px;margin-left:4px;">Whatsapp Message 'sent':</p>
                </div>
                <p style="margin-bottom:0px;">{whatsapp_message.message_body}</p>
                </div>
                """
                
    
    for item in data:
        document = item["documentlist"]["name"]
        document_name = item["document"]["name"]
        
            
        link = whatsapp_message.append("links",{})
        link.link_doctype = document
        link.link_name = document_name
        try:
            update_comment(document,document_name, comment)
        except Exception:
            pass
    
    whatsapp_message.save(ignore_permissions=True)
    