import json

import frappe
from frappe.core.doctype.communication.email import make as create_email

from nextai.funnel.doctype.funnel_task import action_return_keys
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables


def reply_to_mail(action_node, variables):
    node_data = json.loads(action_node.data)

    select_template = node_data.get("select_template")
    email_template = node_data.get("email_template")
    email_subject = node_data.get("email_subject")
    email_content = node_data.get("email_content")

    email_account = node_data["email_account"]

    email_account = frappe.get_doc("Email Account", email_account)
    sender_email = email_account.email_id

    if select_template:
        email_template_doc = frappe.get_doc("Email Template", email_template)
        subject = email_template_doc.subject
        use_html = email_template_doc.use_html
        response_html = email_template_doc.response_html
        response = email_template_doc.response

        if use_html:
            message = response_html
        else:
            message = response
    else:
        subject = email_subject
        message = email_content

    message = format_with_variables(message, variables)
    subject = format_with_variables(subject, variables)

    extra_email_args = variables.get('extra_email_args', {})
    if extra_email_args.get("attachments"):
        extra_email_args["attachments"] = [frappe.attach_print(**attachment) for attachment in
                                           extra_email_args.get("attachments")]

    # FOR EMAIL THREADING
    # reply_to_id = None
    # try:
    #     last_email = variables.get("last_email_data")
    #     if last_email:
    #         reply_to_id = last_email.get("message_id") or None
    #         if reply_to_id:
    #             reply_to_id = '<' + reply_to_id.strip() + '>'
    # except:
    #     pass

    create_email(
        recipients=variables['funnel_email_id'],
        subject=subject,
        content=message,
        sender=sender_email,
        # in_reply_to=reply_to_id,
        send_email=True,
        read_receipt=True,
        **extra_email_args
    )

    return {
        action_return_keys.result: {
            "recepients": variables['funnel_email_id'],
        }
    }
