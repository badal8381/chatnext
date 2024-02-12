import json

import frappe

from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables
from nextai.funnel.doctype.funnel_task.utils.set_funnel_user import funnel_user_id


def send_notification(action_node, variables):
    try:
        node_data = json.loads(action_node.data)
        user_ids = format_with_variables(node_data.get("user_ids"), variables)
        notification_subject = format_with_variables(node_data.get("notification_subject"), variables),
        notification_content = format_with_variables(node_data.get("notification_content"), variables)
        select_doctype = format_with_variables(node_data.get("select_doctype"), variables),
        doc_name = format_with_variables(node_data.get("doc_name"), variables)

        subject = notification_subject
        context = notification_content

        if user_ids:
            notification_doc = {
                "type": "Alert",
                "subject": subject,
                "from_user": funnel_user_id,
                "email_content": context,
                "document_type": select_doctype,
                "document_name": doc_name
            }

            user_ids = [uid.strip() for uid in user_ids.split(',') if uid.strip()]
            for user in user_ids:
                notification = frappe.new_doc("Notification Log")
                notification.update(notification_doc)

                notification.for_user = user
                if notification.for_user != notification.from_user:
                    notification.insert(ignore_permissions=True)

        return {
            "result": user_ids
        }

    except Exception as e:
        frappe.logger('utils').exception(e)
