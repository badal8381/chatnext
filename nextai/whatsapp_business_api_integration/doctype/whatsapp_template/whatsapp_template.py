# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import json
import mimetypes
import re

import frappe
import requests
from frappe.desk.form.utils import get_pdf_link
from frappe.integrations.utils import make_post_request, make_request
from frappe.model.document import Document

from nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message import META_WA_API_URL


class WhatsAppTemplate(Document):
    """Create whatsapp template."""

    def validate(self):
        name = self.name or self.template_name
        if not re.compile("^([_a-z]{1,})([_a-z0-9]*)$").match(name):
            raise Exception(
                "Template name must contain only lowercase letters, underscore and numbers only")

        if self.template:
            template_placeholders = re.findall(r'\{\{\d+\}\}', self.template)
            template_values = self.sample_values.split(
                ",") if self.sample_values else []

            if template_placeholders and not self.sample_values:
                raise Exception("Please enter a valid sample value")

            if len(template_placeholders) != len(template_values):
                raise Exception(
                    "The number of sample values does not match the number of placeholders")
        else:
            frappe.throw("Please provide a template value")

    def after_insert(self):
        """Set template code."""
        self.template_name = self.template_name.lower().replace(' ', '_')
        self.language_code = frappe.db.get_value(
            "Language", self.language
        ).replace('-', '_')

        self.get_settings()
        data = {
            "name": self.template_name,
            "language": self.language_code,
            "category": self.category,
            "components": []
        }

        body = {
            "type": "BODY",
            "text": self.template,
        }
        if self.sample_values:
            body.update({
                "example": {
                    "body_text": [self.sample_values.split(',')]
                }
            })

        data['components'].append(body)
        if self.header_type and self.header:
            data['components'].append(self.get_header())

        # add footer
        if self.footer:
            data['components'].append({
                "type": "FOOTER",
                "text": self.footer
            })

        if self.quick_reply_buttons:
            buttons = []
            for button in self.quick_reply_buttons:
                buttons.append(
                    {
                        "type": "QUICK_REPLY",
                        "text": button.button_text
                    }
                )

            data['components'].append({
                "type": "BUTTONS",
                "buttons": buttons
            })

        try:
            if self.header_type in ["DOCUMENT", "IMAGE", "VIDEO"]:
                sample_media = frappe.get_value(
                    "File", {"file_url": self.sample_media}, "name")
                sample_media_doc = frappe.get_doc("File", sample_media)
                mime_type, _ = mimetypes.guess_type(sample_media_doc.file_url)
                media_file_path = sample_media_doc.get_full_path()

                upload_url = f"{self._url}/{self._version}/{self._app_id}/uploads"
                session_data = {
                    'file_length': sample_media_doc.file_size,
                    'file_type': mime_type,
                    'access_token': self._token
                }

                session_id_res = make_post_request(
                    upload_url, data=session_data)
                session_id = session_id_res.get("id")

                if session_id:
                    media_files = {
                        "file": (
                            "file",
                            open(media_file_path, "rb"),
                            mime_type,
                        )
                    }
                    fb_graph_url = f"{self._url}/{self._version}/{session_id}"
                    response = requests.post(fb_graph_url, headers={
                        "Authorization": "OAuth " + self._token,
                    }, files=media_files)
                    if response.ok:
                        header_media = response.json().get("h")

                if header_media:
                    header_content = {
                        "type": "HEADER",
                        "format": self.header_type,
                        "example": {
                            "header_handle": [
                                header_media
                            ]
                        }
                    }
                    data['components'].append(header_content)

            response = make_post_request(
                f"{self._url}/{self._version}/{self._business_id}/message_templates",
                headers=self._headers, data=json.dumps(data)
            )
            self.id = response['id']
            self.status = response['status']
            self.save()

            # frappe.db.set_value("WhatsApp Template", self.name, "id", response['id'])
        except Exception as e:
            res = frappe.flags.integration_request.json()['error']
            error_message = res.get('error_user_msg', res.get("message"))
            frappe.throw(
                msg=error_message,
                title=res.get("error_user_title", "Error"),
            )

    def get_settings(self):
        """Get whatsapp settings."""
        settings = frappe.get_doc("Whatsapp Settings", "Whatsapp Settings")
        self._token = settings.get_password("access_token")
        self._url = "https://graph.facebook.com"
        self._version = "v18.0"
        self._business_id = settings.business_account_id
        self._app_id = settings.app_id

        self._headers = {
            "authorization": f"Bearer {self._token}",
            "content-type": "application/json"
        }

    def on_trash(self):
        self.get_settings()
        url = f'{META_WA_API_URL}/{self._business_id}/message_templates?name={self.name}'
        try:
            make_request("DELETE", url, headers=self._headers)
        except Exception:
            res = frappe.flags.integration_request.json()['error']
            if res.get("error_user_title") == "Message Template Not Found":
                frappe.msgprint("Deleted locally", res.get(
                    "error_user_title", "Error"), alert=True)
            else:
                frappe.throw(
                    msg=res.get("error_user_msg"),
                    title=res.get("error_user_title", "Error"),
                )

    def get_header(self):
        """Get header format."""
        header = {
            "type": "header",
            "format": self.header_type
        }
        if self.header_type == "TEXT":
            header['text'] = self.header

        else:
            if not self.sample:
                key = frappe.get_doc(
                    self.doctype, self.name).get_document_share_key()
                link = get_pdf_link(self.doctype, self.name)
                self.sample = f'{frappe.utils.get_url()}{link}&key={key}'
            header.update({"example": {
                "header_handle": [self.sample]
            }})

        return header


@frappe.whitelist()
def fetch():
    """Fetch templates from meta."""

    # get credentials
    settings = frappe.get_doc("Whatsapp Settings", "Whatsapp Settings")
    token = settings.get_password("access_token")
    url = "https://graph.facebook.com"
    version = "v18.0"
    business_id = settings.business_account_id

    headers = {
        "authorization": f"Bearer {token}",
        "content-type": "application/json"
    }

    try:
        response = make_request(
            "GET",
            f"{url}/{version}/{business_id}/message_templates",
            headers=headers,
        )

        # Set the status of existing documents to "DELETED"
        frappe.db.sql("""
            UPDATE `tabWhatsApp Template`
            SET status = 'DELETED'
        """)

        for template in response['data']:
            # set flag to insert or update
            flags = 1
            if frappe.db.exists("WhatsApp Template", template['name']):
                doc = frappe.get_doc("WhatsApp Template", template['name'])
            else:
                flags = 0
                doc = frappe.new_doc("WhatsApp Template")
                doc.template_name = template['name']

            doc.status = template['status']
            doc.language_code = template['language']
            doc.category = template['category']
            doc.id = template['id']

            doc.header_type = "NONE"
            # update components
            for component in template['components']:

                # update header
                if component['type'] == "HEADER":
                    doc.header_type = component['format']

                    # if format is text update sample text
                    if component['format'] == 'TEXT':
                        doc.header = component['text']
                # Update footer text
                elif component['type'] == 'FOOTER':
                    doc.footer = component['text']

                elif component['type'] == "BUTTONS":

                    for button in component['buttons']:
                        filtered_buttons = [
                            i for i in doc.quick_reply_buttons if i.button_text == button["text"]]
                        if not len(filtered_buttons):
                            new_button_doc = frappe.new_doc(
                                "WhatsApp Template Quick Reply Button")
                            new_button_doc.button_text = button['text']
                            new_button_doc.parent = template['name']
                            new_button_doc.parentfield = 'quick_reply_buttons'
                            new_button_doc.parenttype = 'WhatsApp Template'
                            new_button_doc.insert()
                # update template text
                elif component['type'] == 'BODY':
                    doc.template = component['text']
                    if component.get('example'):
                        doc.sample_values = ','.join(
                            component['example']['body_text'][0])

            # if document exists update else insert
            # used db_update and db_insert to ignore hooks
            if flags:
                doc.db_update()
            else:
                doc.db_insert()
            frappe.db.commit()

    except Exception as e:
        res = frappe.flags.integration_request.json()['error']
        error_message = res.get('error_user_msg', res.get("message"))
        frappe.throw(
            msg=error_message,
            title=res.get("error_user_title", "Error"),
        )

    return "Successfully fetched templates from meta"


@frappe.whitelist()
def fetchTemplate(template_name):
    """Fetch templates from meta."""

    # get credentials
    settings = frappe.get_doc("Whatsapp Settings", "Whatsapp Settings")
    token = settings.get_password("access_token")
    url = "https://graph.facebook.com"
    version = "v18.0"
    business_id = settings.business_account_id

    headers = {
        "authorization": f"Bearer {token}",
        "content-type": "application/json"
    }

    found = 0

    try:
        response = make_request(
            "GET",
            f"{url}/{version}/{business_id}/message_templates",
            headers=headers,
        )

        for template in response['data']:
            if not template_name == template['name']:
                continue
            found = 1
            # set flag to insert or update
            flags = 1
            if frappe.db.exists("WhatsApp Template", template['name']):
                doc = frappe.get_doc("WhatsApp Template", template['name'])
            else:
                flags = 0
                doc = frappe.new_doc("WhatsApp Template")
                doc.template_name = template['name']

            doc.status = template['status']
            doc.language_code = template['language']
            doc.category = template['category']
            doc.id = template['id']

            doc.header_type = "NONE"
            # update components
            for component in template['components']:

                print(component)

                # update header
                if component['type'] == "HEADER":
                    doc.header_type = component['format']

                    # if format is text update sample text
                    if component['format'] == 'TEXT':
                        doc.header = component['text']
                # Update footer text
                elif component['type'] == 'FOOTER':
                    doc.footer = component['text']

                # update template text
                elif component['type'] == 'BODY':
                    doc.template = component['text']
                    if component.get('example'):
                        doc.sample_values = ','.join(
                            component['example']['body_text'][0])

            print(f"{flags} :- ", doc.as_dict())
            # if document exists update else insert
            # used db_update and db_insert to ignore hooks
            if flags:
                doc.db_update()
            else:
                doc.db_insert()
            frappe.db.commit()

    except Exception as e:
        res = frappe.flags.integration_request.json()['error']
        error_message = res.get('error_user_msg', res.get("message"))
        frappe.throw(
            msg=error_message,
            title=res.get("error_user_title", "Error"),
        )

    return "Successfully fetched template from meta" if found == 1 else "Cannot fetch this template from meta"
