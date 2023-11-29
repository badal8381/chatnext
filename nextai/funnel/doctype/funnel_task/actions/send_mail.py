import json

import frappe

from nextai.funnel.doctype.funnel_task import action_return_keys
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables
from nextai.funnel.doctype.funnel_task.utils.get_assigned_users import get_assigned_users


def send_mail(action_node, variables):
    node_data = json.loads(action_node.data)
    src_doc = variables['doc']

    send_to_assigned_users_also = node_data["sendToAssignedUsersAlso"]
    recepients = node_data["recepients"]
    email_recepients = []
    email_recepients_cc = []
    for r in recepients:
        recepient_field = r["recepientField"]
        if recepient_field:
            recepient_field = format_with_variables(recepient_field, variables)
        rec = src_doc.get(recepient_field)
        if rec:
            user = frappe.get_doc("User", rec)
            if user.email:
                email_recepients.append(user.email)

        if r['cc']:
            cc = r['cc']
            if cc:
                cc = format_with_variables(cc, variables)
            cc = [c.strip() for c in cc.split(",")]
            email_recepients_cc += cc

    if send_to_assigned_users_also:
        assigned_users = get_assigned_users(src_doc.get("doctype"), src_doc.get("name"))
        for user in assigned_users:
            if user.get("allocated_to"):
                # check if a email or not
                if "@" in user.get("allocated_to"):
                    email_recepients_cc.append(user.get("allocated_to"))
                else:
                    user_doc = frappe.get_doc("User", user.get("allocated_to"))
                    if user_doc.email:
                        email_recepients_cc.append(user_doc.email)

    email_account = node_data["emailAccount"]
    email_account = frappe.get_doc("Email Account", email_account)
    sender_email = email_account.email_id

    email_template = node_data["emailTemplate"]
    email_template_doc = frappe.get_doc("Email Template", email_template)

    subject = email_template_doc.subject
    use_html = email_template_doc.use_html
    response_html = email_template_doc.response_html
    response = email_template_doc.response

    if use_html:
        message = response_html
    else:
        message = response

    args = {
        "node_data": node_data,
        **variables,
    }

    message = frappe.render_template(message, args)
    subject = frappe.render_template(subject, args)

    # remove from cc if in to
    email_recepients_cc = [e for e in email_recepients_cc if e not in email_recepients]

    extra_email_args = variables.get('extra_email_args', {})
    if extra_email_args.get("attachments"):
        extra_email_args["attachments"] = [frappe.attach_print(**attachment) for attachment in
                                           extra_email_args.get("attachments")]

    mail_result = frappe.sendmail(
        recipients=email_recepients,
        subject=subject,
        message=message,
        cc=email_recepients_cc,
        sender=sender_email,
        **extra_email_args
    )

    return {
        action_return_keys.result: {
            "variables": variables,
            "mail_result": mail_result
        }
    }
