import json
from datetime import datetime, timedelta

import frappe


def set_value(action_node, task_data):
    action_data = json.loads(action_node.data)
    src_doc = task_data['doc']
    doc = frappe.get_doc(src_doc["doctype"], src_doc["name"])

    if action_data['scope'] == "root":
        doc.set(action_data["field"], action_data["value"])

    doc.save()
    return {
        "result": {
            **task_data,
            "doc": doc.as_dict()
        }
    }


def wait(action_node, task_data):
    action_data = json.loads(action_node.data)
    return {
        "result": {
            **task_data
        },
        "execute_after": datetime.now() + timedelta(0, int(action_data["seconds"])),
        "info": {
            "action": "wait",
            "amount": action_data["seconds"]
        }
    }


def increment(action_node, task_data):
    action_data = json.loads(action_node.data)
    src_doc = task_data['doc']
    doc = frappe.get_doc(src_doc["doctype"], src_doc["name"])

    if action_data['scope'] == "root":
        doc.set(action_data["field"], int(action_data["amount"]) + int(doc.get(action_data["field"])))

    doc.save()
    return {
        "result": {
            **task_data,
            "doc": doc.as_dict()
        }
    }


def conditional(action_node, task_data):
    action_data = json.loads(action_node.data)
    src_doc = task_data['doc']
    doc = frappe.get_doc(src_doc["doctype"], src_doc["name"])

    target_handle_id = "no"
    if action_data['scope'] == "root":
        print("root scope", action_data['comparison'])
        if action_data['comparison'] == "equal":
            print("equal comparison", doc.get(action_data["field"]), action_data['value'])
            if str(doc.get(action_data["field"])).strip() == str(action_data['value']).strip():
                print("yeah equal")
                target_handle_id = "yes"

    return {
        "result": {
            **task_data
        },
        "source_handle_id": target_handle_id
    }


def send_mail(action_node, task_data):
    print("send mail action", action_node, task_data)

    action_data = json.loads(action_node.data)
    src_doc = task_data['doc']
    doc = frappe.get_doc(src_doc["doctype"], src_doc["name"])

    mail_address = action_data["mail_address"]
    message = "Test Message"
    heading = "Heading"

    frappe.sendmail(
        recipients=[mail_address],
        subject=heading,
        header=heading,
        template='funnel_mail_action_template',
        args=dict(
            message=message,
            heading=heading,
        )
    )

    # recipients = [
    # 'gavin@erpnext.com',
    # 'hussain@erpnext.com'
    # ]
    # frappe.sendmail(
    #     recipients=recipients,
    #     subject=frappe._('Birthday Reminder'),
    #     template='birthday_reminder',
    #     args=dict(
    #         reminder_text=reminder_text,
    #         birthday_persons=birthday_persons,
    #         message=message,
    #     ),
    #     header=_('Birthday Reminder 🎂')
    # )
    return {
        "result": {
            **task_data
        }
    }
