import json
import frappe
from nextai.config.api import API_URL
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables
from nextai.funnel.doctype.funnel_task import action_return_keys
from nextai.utils import send_authorized_core_request


def create_google_meet_link(action_node, variables):
    node_data = json.loads(action_node.data)

    meet_title = node_data.get("meet_title")
    description = node_data.get("description")
    start_time = node_data.get("start_time")
    duration = node_data.get("duration_in_minutes")
    creator_mail_id = node_data.get("creator_mail_id")
    attendees_list = node_data.get("attendees_list")


    meet_title = format_with_variables(meet_title, variables)
    description = format_with_variables(description, variables)
    start_time = format_with_variables(start_time, variables)
    duration = format_with_variables(duration, variables)
    creator_mail_id = format_with_variables(creator_mail_id, variables)
    attendees_list = format_with_variables(attendees_list, variables)

    attendees_list = [x.strip() for x in attendees_list.split(",")]

    payload = {
        "summary": meet_title,
        "description": description,
        "start_time": start_time,
        "duration_minutes": duration,
        "imporsonate_user": creator_mail_id,
        "user_mails": attendees_list
    }

    response = send_authorized_core_request(payload, "POST","chatnext_core.clients.google_client.generate_google_meet_link")

    meet_link = response.json().get("message")

    meet_link_variable = node_data.get("answer_var")
    variables[meet_link_variable] = meet_link

    return {
        action_return_keys.result: response.json().get("message")
    }
