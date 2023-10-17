import json
import re
import traceback

import frappe

from nextai.funnel.doctype.funnel_task import action_return_keys
from nextai.funnel.doctype.funnel_task.utils.get_associated_contacts import get_associated_contacts
from nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message import send_templated_message


def send_whatsapp(action_node, task_data):
    node_data = json.loads(action_node.data)
    src_doc = task_data['doc']

    execution_log = task_data.get("execution_log") or []
    execution_log.append("send_whatsapp")

    whatsapp_template_parameters = []
    for parameter in node_data.get("whatsapp_template_parameters") or []:
        if parameter["set_custom_value"]:
            whatsapp_template_parameters.append(parameter["textField"])
        else:
            field = parameter["selectField"]
            if field.startswith("trigger."):
                doc_field = field.replace("trigger.", "")
                whatsapp_template_parameters.append(src_doc.get(doc_field))
            elif field.startswith("contact."):
                doc_field = field.replace("contact.", "")
                contacts = get_associated_contacts(src_doc.get("doctype"), src_doc.get("name"))
                if len(contacts):
                    first_contact = contacts[0]
                    contact_doc = frappe.get_doc("Contact", first_contact)
                    whatsapp_template_parameters.append(contact_doc.get(doc_field))
    template_data = []
    for parameter in whatsapp_template_parameters:
        template_data.append({
            "type": "text",
            "text": str(parameter or "")
        })

    template = node_data["whatsapp_template"]

    whatsapp_recepients = node_data["whatsapp_recepients"]

    exceptions_ = []
    for recipient in whatsapp_recepients:
        execution_log.append({
            "recipient": recipient,
        })
        if recipient["select_contact_manually"]:
            send_templated_message(recipient["contact"], template, json.dumps(template_data))
        else:
            try:
                contact_field = recipient["contact_field"]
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
                    contacts = get_associated_contacts(src_doc.get("doctype"), src_doc.get("name"))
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
        action_return_keys.result: {
            **task_data,
            "execution_log": execution_log
        }
    }
