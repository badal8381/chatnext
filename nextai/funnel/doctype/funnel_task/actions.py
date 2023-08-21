import json
from datetime import datetime, timedelta

import frappe

from nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message import send_templated_message


def set_value(action_node, task_data):
    action_data = json.loads(action_node.data)
    src_doc = task_data['doc']
    doc = frappe.get_doc(src_doc["doctype"], src_doc["name"])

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
    filter_result = task_data.get('filter_result') or {}
    if action_data['comparison'] == "equal":
        if str(doc.get(action_data["field"])).strip() == str(action_data['value']).strip():
            target_handle_id = "yes"

    print(filter_result)

    return {
        "result": {
            **task_data,
            "filter_result": {
                **filter_result,
                "conditional_result": target_handle_id,
                "conditional_field": action_data["field"],
                "conditional_value": action_data["value"],
            }
        },
        "source_handle_id": target_handle_id
    }


def send_mail(action_node, task_data):
    action_data = json.loads(action_node.data)
    filter_result = task_data.get('filter_result') or {}
    mail_address = action_data["mail_address"]
    message = "Test Message"
    heading = "Heading"
    print(mail_address, message, heading, filter_result)
    mail_result = frappe.sendmail(
        recipients=[mail_address],
        subject=heading,
        header=heading,
        template='funnel_mail_action_template',
        args={
            "message": message,
            "heading": heading,
            **filter_result,
        }
    )

    return {
        "result": {
            **task_data,
            "mail_result": mail_result
        },
        "info": {
            "action": "sendmail",
            "to": mail_address
        }
    }


def send_template_whatsapp_message(action_node, task_data):
    action_data = json.loads(action_node.data)
    contact = action_data["contact"]
    template = action_data["template"]
    template_data = action_data["template_data"]
    send_templated_message(contact, template, template_data)
    return {
        "result": {
            **task_data,
        },
        "info": {
            "action": "send_template_whatsapp_message",
            "contact": contact,
            "template": template,
            "template_data": template_data,
        }
    }
