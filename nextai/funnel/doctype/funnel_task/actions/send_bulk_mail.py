import json
import random
from hashlib import blake2b

import frappe
import spintax
from frappe.core.doctype.communication.email import make as create_email
from frappe.utils import now

from nextai.funnel.doctype.funnel_task import action_return_keys
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables
from nextai.utils import get_host_with_protocol


def create_email_image_id(recepients):
    rec_str = recepients if isinstance(recepients, str) else ",".join(recepients)
    current_time_str = str(now())
    site_hash = blake2b(digest_size=15)
    site_hash.update(bytes(rec_str, 'utf-8'))
    site_hash.update(bytes(current_time_str, 'utf-8'))
    return site_hash.hexdigest()


def send_bulk_mail(action_node, variables):
    node_data = json.loads(action_node.data)

    selectSpecificMailAccounts = node_data.get("selectSpecificMailAccounts")
    mail_accounts = node_data.get("mail_accounts")
    select_template = node_data.get("select_template")
    email_template = node_data.get("email_template")
    email_subject = node_data.get("email_subject")
    email_content = node_data.get("email_content")
    recipients = node_data["recipients"]
    cc = node_data.get("cc")
    bcc = node_data.get("bcc")

    sequence = variables.get("sequence")
    if selectSpecificMailAccounts:
        mail_accs = [mail_account.get("email_account") for mail_account in mail_accounts]
        sequence = sequence or random.randint(1, len(mail_accs))
        sequence = sequence - 1
        selected_mail = mail_accs[sequence % len(mail_accs)]
        selected_mail_account = frappe.get_doc("Email Account", selected_mail).as_dict()
    else:
        email_accounts = frappe.get_all("Email Account", fields=["*"], filters={"enable_outgoing": 1})
        sequence = sequence or random.randint(1, len(email_accounts))
        sequence = sequence - 1
        selected_mail_account = email_accounts[sequence % len(email_accounts)]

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

    variables['sender_email_account'] = selected_mail_account

    message = format_with_variables(message, variables)
    message = spintax.spin(message)

    subject = format_with_variables(subject, variables)
    recipients = format_with_variables(recipients, variables)
    cc = format_with_variables(cc, variables)
    bcc = format_with_variables(bcc, variables)

    email_recepients = [r for r in recipients.split(",") if r]
    email_recepients_cc = [r for r in cc.split(",") if r]
    email_recepients_bcc = [r for r in bcc.split(",") if r]

    extra_email_args = variables.get('extra_email_args', {})
    attachments = extra_email_args.get("attachments") or []
    if extra_email_args.get("attachments"):
        attachments = [frappe.attach_print(**attachment) for attachment in extra_email_args.get("attachments")]

    email_image_id = create_email_image_id(email_recepients)
    host = get_host_with_protocol()
    message = message + '<img alt="" src="' + host + '/email/image?' + email_image_id + '">'
    make_response = create_email(
        recipients=email_recepients,
        cc=email_recepients_cc,
        bcc=email_recepients_bcc,
        subject=subject,
        content=message,
        sender=selected_mail_account.get("email_id"),
        send_email=True,
        read_receipt=True,
        **{
            **extra_email_args,
            "attachments": attachments,
        }
    )

    comm_name = make_response.get("name")

    if comm_name:
        ei_map_doc = frappe.new_doc("CN Email Image Map")
        ei_map_doc.communication = comm_name
        ei_map_doc.image_id = email_image_id
        ei_map_doc.save()

    variables['funnel_email_id'] = email_recepients[0]

    return {
        action_return_keys.result: {
            "cc": email_recepients_cc,
            "recepients": email_recepients,
            "bcc": email_recepients_bcc,
            "communication": comm_name
        }
    }
