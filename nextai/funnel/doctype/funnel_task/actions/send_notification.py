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
        docname = format_with_variables(node_data.get("docname"), variables)

        connect_to_doc = node_data.get("connectToDoc")
        doctype = node_data.get("doctype")

        subject = notification_subject
        context = notification_content

        sent_notifications = []

        if user_ids:
            user_ids = [uid.strip() for uid in user_ids.split(',') if uid.strip()]
            for user_id in user_ids:
                notification = frappe.new_doc("Notification Log")
                notification.update({
                    "type": "Alert",
                    "subject": subject,
                    "from_user": funnel_user_id,
                    "email_content": context,
                    'for_user': user_id
                })

                if connect_to_doc:
                    notification.update({
                        "document_type": doctype,
                        "document_name": docname
                    })

                if notification.for_user != notification.from_user:
                    notification.insert(ignore_permissions=True)

                    sent_notifications.append({
                        'user': notification.for_user,
                        'notification': notification.name
                    })
                else:
                    sent_notifications.append({
                        'user': notification.for_user,
                        'status': 'not-sent as same user'
                    })

        return {
            "result": {
                'notifications': sent_notifications,
                'user_ids': user_ids,
            }
        }

    except Exception as e:
        frappe.logger('utils').exception(e)
