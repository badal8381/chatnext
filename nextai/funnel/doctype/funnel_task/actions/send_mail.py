import json

import frappe
from frappe.core.doctype.communication.email import make as create_email
from nextai.funnel.doctype.funnel_task import action_return_keys
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)
from nextai.funnel.doctype.funnel_task.utils.get_assigned_users import (
    get_assigned_users,
)
from nextai.funnel.doctype.funnel_task.utils.logger import debug


def send_mail(action_node, variables):
    node_data = json.loads(action_node.data)
    doc = variables.get("doc")

    select_template = node_data.get("select_template")
    email_template = node_data.get("email_template")
    email_subject = node_data.get("email_subject")
    email_content = node_data.get("email_content")
    send_to_assigned_users = node_data.get("send_to_assigned_users")

    email_account = node_data.get("email_account")
    recepients = node_data.get("recepients")  # older version

    recipients = node_data.get("recipients")
    cc = node_data.get("cc")
    bcc = node_data.get("bcc")
    sender_user_id = node_data.get("sender_user_id")

    email_recepients = []
    email_recepients_cc = []
    email_recepients_bcc = []

    assigned_users = get_assigned_users(doc.get("doctype"), doc.get("name")) if doc else []
    assigned_user_ids = []
    if assigned_users:
        for user_id in assigned_users:
            if user_id:
                # check if an email or not
                if "@" in user_id:
                    assigned_user_ids.append(user_id)
                else:
                    user_doc = frappe.get_doc("User", user_id)
                    email = user_doc.get("email")
                    if "@" in email:
                        assigned_user_ids.append(email)
                    else:
                        debug(
                            "cannot send email to user: "
                            + user_id
                            + " as no email found"
                        )

    variables['doc_assigned_to'] = ','.join(assigned_user_ids) if assigned_users else ''

    if recipients:
        recipients = format_with_variables(recipients, variables)
        cc = format_with_variables(cc, variables)
        bcc = format_with_variables(bcc, variables)
        sender_user_id = format_with_variables(sender_user_id, variables)
        email_recepients = [r.strip() for r in recipients.split(",") if r]
        email_recepients_cc = [r.strip() for r in cc.split(",") if r]
        email_recepients_bcc = [r.strip() for r in bcc.split(",") if r]
    else:
        # to support the old version
        for r in recepients:
            recipient_field = r["recipient"]
            if recipient_field:
                recipient_field = format_with_variables(recipient_field, variables)
                email_recepients.append(recipient_field)

            recipient_cc_field = r.get("cc")
            if recipient_cc_field:
                recipient_cc_field = format_with_variables(
                    recipient_cc_field, variables
                )
                recipient_cc_field = [c.strip() for c in recipient_cc_field.split(",")]
                email_recepients_cc += recipient_cc_field

    if send_to_assigned_users:
        email_recepients_cc += assigned_user_ids

    sender_email = None
    if email_account:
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

    extra_email_args = variables.get("extra_email_args", {})
    email_attachments = extra_email_args.get("attachments", [])
    if extra_email_args.get("attachments"):
        email_attachments = [
            (
                attachment
                if isinstance(attachment, str)
                else frappe.attach_print(**attachment)
            )
            for attachment in extra_email_args.get("attachments", [])
        ]

    if node_data.get("link_doctype"):
        doctype = node_data["doctype"]
        docname = node_data["docname"]
        docname = format_with_variables(docname, variables)
        extra_email_args["doctype"] = doctype
        extra_email_args["name"] = docname

        if node_data.get("attach_print") and not node_data.get("attach_prints"):
            print_format = node_data.get("print_format")
            email_attachments.append(
                frappe.attach_print(
                    doctype,
                    docname,
                    print_format=print_format if print_format else None,
                )
            )

    if node_data.get("attach_prints"):
        attachments = node_data.get("attachments", []) or []
        for attachment in attachments:
            doctype = attachment["doctype"]
            docname = attachment["docname"]
            docname = format_with_variables(docname, variables)
            if attachment.get("is_variable"):
                variable_print_format = attachment.get("variable_print_format")
                print_format = format_with_variables(variable_print_format, variables)
            else:
                print_format = attachment.get("print_format")
            email_attachments.append(
                frappe.attach_print(
                    doctype,
                    docname,
                    print_format=print_format if print_format else None,
                )
            )
    prev_user_id = frappe.session.user
    if sender_user_id:
        frappe.session.user = sender_user_id
    create_email(
        recipients=email_recepients,
        subject=subject,
        content=message,
        cc=email_recepients_cc,
        bcc=email_recepients_bcc,
        sender=sender_email,
        send_email=True,
        read_receipt=True,
        **{
            **extra_email_args,
            "attachments": email_attachments,
        }
    )

    variables["funnel_email_id"] = email_recepients[0]

    frappe.session.user = prev_user_id
    return {
        action_return_keys.result: {
            "cc": email_recepients_cc,
            "bcc": email_recepients_bcc,
            "recepients": email_recepients,
        }
    }
