import json
import re
import traceback
from datetime import datetime, timedelta

import frappe

from nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message import send_templated_message
from . import utils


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


def doc_filter(action_node, task_data):
    action_data = json.loads(action_node.data)
    src_doc = task_data['doc']
    doc = frappe.get_doc(src_doc["doctype"], src_doc["name"])
    target_handle_id = "yes"

    for filter in action_data["filters"]:
        field = filter.get("field")
        match = filter.get("match")
        select = filter.get("select")
        select_data = filter.get("select_data")
        value = filter.get("value")

        if select:
            value = select_data

        if match == "equals":
            if str(doc.get(field)).strip() != str(value).strip():
                target_handle_id = "no"
                break
        elif match == "not_equals":
            if str(doc.get(field)).strip() == str(value).strip():
                target_handle_id = "no"
                break
        elif match == "contains":
            if str(value) not in str(doc.get(field)):
                target_handle_id = "no"
                break
        elif match == "not_contains":
            if str(value) in str(doc.get(field)):
                target_handle_id = "no"
                break
        elif match == "regex":
            try:
                if not re.compile(value).match(str(doc.get(field))):
                    target_handle_id = "no"
                    break
            except Exception as e:
                raise Exception("Invalid regex (" + value + ") in filter, " + str(e))
        elif match == "is_set":
            if not doc.get(field) and str(doc.get(field)) != "0":
                target_handle_id = "no"
                break
        elif match == "is_not_set":
            if doc.get(field) or str(doc.get(field)) == "0":
                target_handle_id = "no"
                break
        else:
            raise Exception("Invalid match type in filter: " + str(match))

    return {
        "result": {
            **task_data,
            "filter_result": {
                "filter_result": target_handle_id,
                "filters": action_data["filters"]
            }
        },
        "source_handle_id": target_handle_id
    }


def send_mail(action_node, task_data):
    action_data = json.loads(action_node.data)
    src_doc = task_data['doc']

    sendToAssignedUsersAlso = action_data["sendToAssignedUsersAlso"]
    recepients = action_data["recepients"]
    email_recepients = []
    email_recepients_cc = []
    for r in recepients:
        recepient_field = r["recepientField"]
        rec = src_doc.get(recepient_field)
        if rec:
            user = frappe.get_doc("User", rec)
            if user.email:
                email_recepients.append(user.email)

        if r['cc']:
            cc = r['cc']
            cc = [c.strip() for c in cc.split(",")]
            email_recepients_cc += cc

    if sendToAssignedUsersAlso:
        assigned_users = utils.get_assigned_users(src_doc.get("doctype"), src_doc.get("name"))
        for user in assigned_users:
            if user.get("allocated_to"):
                # check if a email or not
                if "@" in user.get("allocated_to"):
                    email_recepients_cc.append(user.get("allocated_to"))
                else:
                    user_doc = frappe.get_doc("User", user.get("allocated_to"))
                    if user_doc.email:
                        email_recepients_cc.append(user_doc.email)

    emailAccount = action_data["emailAccount"]
    email_account = frappe.get_doc("Email Account", emailAccount)
    sender_email = email_account.email_id

    emailTemplate = action_data["emailTemplate"]
    email_template_doc = frappe.get_doc("Email Template", emailTemplate)

    subject = email_template_doc.subject
    use_html = email_template_doc.use_html
    response_html = email_template_doc.response_html
    response = email_template_doc.response

    if use_html:
        message = response_html
    else:
        message = response

    args = {
        **task_data,
        "action": action_data
    }

    message = frappe.render_template(message, args)
    subject = frappe.render_template(subject, args)

    # remove from cc if in to
    email_recepients_cc = [e for e in email_recepients_cc if e not in email_recepients]

    mail_result = frappe.sendmail(
        recipients=email_recepients,
        subject=subject,
        message=message,
        cc=email_recepients_cc,
        sender=sender_email,
    )

    return {
        "result": {
            **task_data,
            "mail_result": mail_result
        },
        "info": {
            "action": "sendmail",
            # "to": mail_address
        }
    }


def send_template_whatsapp_message(action_node, task_data):
    action_data = json.loads(action_node.data)
    src_doc = task_data['doc']

    execution_log = task_data.get("execution_log") or []
    execution_log.append("send_template_whatsapp_message")

    whatsapp_template_parameters = []
    for parameter in action_data["whatsapp_template_parameters"]:
        if parameter["set_custom_value"]:
            whatsapp_template_parameters.append(parameter["textField"])
        else:
            field = parameter["selectField"]
            if field.startswith("trigger."):
                doc_field = field.replace("trigger.", "")
                whatsapp_template_parameters.append(src_doc.get(doc_field))

    template_data = []
    for parameter in whatsapp_template_parameters:
        template_data.append({
            "type": "text",
            "text": str(parameter)
        })

    template = action_data["whatsapp_template"]

    whatsapp_recepients = action_data["whatsapp_recepients"]

    exceptions_ = []
    for recepient in whatsapp_recepients:
        execution_log.append({
            "recepient": recepient,
        })
        if recepient["select_contact_manually"]:
            send_templated_message(recepient["contact"], template, json.dumps(template_data))
        else:
            try:
                contact_field = recepient["contact_field"]
                execution_log.append({
                    "contact_field": contact_field,
                })
                if contact_field.startswith("trigger."):
                    doc_field = contact_field.replace("trigger.", "")
                    whatsapp = src_doc.get(doc_field)
                    execution_log.append({
                        "doc_field": doc_field,
                        "whatsapp": whatsapp,
                    })
                    if whatsapp:
                        # verify and format whatsapp number
                        whatsapp = str(whatsapp).strip()

                        if whatsapp.startswith("+"):
                            whatsapp = whatsapp[1:]

                        if not re.compile("^([0-9]*)$").match(whatsapp):
                            exceptions_.append(
                                "Invalid whatsapp id found in " + str(doc_field) + " (not all digits):" + whatsapp +
                                "\n" + traceback.format_exc()
                            )
                        elif len(whatsapp) < 10:
                            exceptions_.append(
                                "Invalid whatsapp id found in " + str(doc_field) + " (length less than 10):" +
                                whatsapp + "\n" + traceback.format_exc()
                            )
                        elif len(whatsapp) > 12:
                            exceptions_.append(
                                "Invalid whatsapp id found in " + str(doc_field) + " (length greater than 12):"
                                + whatsapp + "\n" + traceback.format_exc()
                            )
                        else:
                            if len(whatsapp) == 10:
                                whatsapp = "91" + whatsapp

                            # check if a contact exists with this whatsapp id
                            contacts = frappe.db.sql("""
                                select name
                                from
                                `tabContact` where
                                whatsapp_id = %(whatsapp)s
                            """, values={"whatsapp": whatsapp}, as_dict=1)

                            if len(contacts):
                                contact = contacts[0].name
                                execution_log.append({
                                    "found_contact": contact,
                                })
                                send_templated_message(contact, template, json.dumps(template_data))
                            else:
                                # check if a valid phone number

                                # create a contact with this whatsapp id
                                contact = frappe.new_doc("Contact")
                                contact.whatsapp_id = whatsapp
                                contact.first_name = whatsapp
                                contact.last_name = "(whatsapp)"
                                contact.save()
                                contact.reload()
                                execution_log.append({
                                    "created_contact": contact.name,
                                    "whatsapp": contact.whatsapp_id,
                                })
                                send_templated_message(contact.name, template, json.dumps(template_data))
                    else:
                        exceptions_.append("No whatsapp id found in " + str(doc_field) + "\n" + traceback.format_exc())

                elif contact_field == "connected_contact":
                    contacts = utils.get_associated_contacts(src_doc.get("doctype"), src_doc.get("name"))
                    if len(contacts):
                        first_contact = contacts[0]
                        send_templated_message(first_contact, template, json.dumps(template_data))
                else:
                    exceptions_.append("Invalid contact field: " + str(contact_field) + "\n" + traceback.format_exc())
            except Exception as e:
                exceptions_.append(str(e) + "\n" + traceback.format_exc())

    if len(exceptions_):
        raise Exception("\n\n".join(exceptions_))

    return {
        "result": {
            **task_data,
            "execution_log": execution_log
        },
        "info": {
            "action": "send_template_whatsapp_message",
            "template": template,
            "template_data": json.dumps(template_data),
            "whatsapp_recepients": whatsapp_recepients,
        }
    }


def execute_custom_node(action_node, task_data, node_doc=None):
    if not node_doc:
        node_doc = frappe.get_doc("Funnel Node", action_node.node_id)

    if not node_doc:
        raise Exception("No node found with id:" + node_doc.name)

    if not node_doc.is_custom:
        raise Exception("Node is not custom node:" + node_doc.name)

    python_function_dotted_path = node_doc.python_function_dotted_path
    if not python_function_dotted_path:
        raise Exception("No python function defined for node:" + node_doc.name)

    print("python_function_dotted_path", python_function_dotted_path)
    action_data = json.loads(action_node.data)
    print(action_data)
    print(task_data)
    #
    try:
        frappe.call(python_function_dotted_path, action_data=action_data, task_data=task_data)
    except Exception as e:
        print("Error executing custom node:" + str(e))
        raise Exception("Error executing custom node:" + str(e))

    # frappe.enqueue(python_function_dotted_path, is_async=True, action_node=action_node, task_data=task_data,
    #                enqueue_after_commit=True, at_front=True)
