import json
import re

import frappe

from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables
from nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message import send_templated_message


def send_template_whatsapp(action_node, variables):
    node_data = json.loads(action_node.data)

    whatsapp_template_parameters = []
    for parameter in node_data.get("whatsapp_template_parameters") or []:
        formatted_parameter = format_with_variables(parameter["parameter"], variables)
        whatsapp_template_parameters.append(formatted_parameter)

    template_data = []
    for parameter in whatsapp_template_parameters:
        template_data.append({
            "type": "text",
            "text": str(parameter or "")
        })

    template = node_data["whatsapp_template"]
    whatsapp_id = node_data["whatsapp_id"]
    if whatsapp_id:
        whatsapp_id = format_with_variables(whatsapp_id, variables)
        whatsapp = str(whatsapp_id).strip()

        if whatsapp.startswith("+"):
            whatsapp = whatsapp[1:]

        if not re.compile("^([0-9]*)$").match(whatsapp):
            raise Exception("Invalid whatsapp id (contains non-numeric characters):" + whatsapp)
        elif len(whatsapp) < 10:
            raise Exception('Invalid whatsapp id (length less than 10):' + whatsapp)
        elif len(whatsapp) > 12:
            raise Exception('Invalid whatsapp id (length greater than 12):' + whatsapp)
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
                send_templated_message(contact, template, json.dumps(template_data))
                if not variables.get("contact_name"):
                    variables["contact_name"] = contact
            else:
                # create a contact with this whatsapp id
                contact = frappe.new_doc("Contact")
                contact.whatsapp_id = whatsapp
                contact.first_name = whatsapp
                contact.last_name = "(whatsapp)"
                contact.save()
                frappe.db.commit()
                contact.reload()
                if not variables.get("contact_name"):
                    variables["contact_name"] = contact.name
                send_templated_message(contact.name, template, json.dumps(template_data))
    else:
        raise Exception("No whatsapp id found")
    return {}
