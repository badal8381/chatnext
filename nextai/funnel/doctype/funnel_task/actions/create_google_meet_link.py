import datetime
import json

from nextai.funnel.doctype.funnel_task import action_return_keys
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)
from nextai.utils import send_authorized_core_request


def create_google_meet_link(action_node, variables):
    # Load the action node data
    node_data = json.loads(action_node.data)
    meet_title = node_data.get("meet_title")
    description = node_data.get("description")
    meeting_date_time = node_data.get("meeting_date_time")
    duration = node_data.get("duration_in_minutes")
    creator_mail_id = node_data.get("creator_mail_id")
    attendees_list = node_data.get("attendees_list")
    credential = node_data.get("credential")

    # Format variables in the data
    meet_title = format_with_variables(meet_title, variables)
    description = format_with_variables(description, variables)
    meeting_date_time = format_with_variables(meeting_date_time, variables)
    duration = format_with_variables(duration, variables)
    creator_mail_id = format_with_variables(creator_mail_id, variables)
    attendees_list = format_with_variables(attendees_list, variables)
    credential = format_with_variables(credential, variables)

    # Prepare the attendees list
    attendees_list = [x.strip() for x in attendees_list.split(",")]

    try:
        data_time = datetime.datetime.strptime(meeting_date_time, '%Y-%m-%d %H:%M') \
            if len(meeting_date_time) == 16 else \
            datetime.datetime.strptime(meeting_date_time, '%Y-%m-%d %H:%M:%S')
        meeting_date_time = data_time.strftime('%Y-%m-%d %H:%M:%S')
    except ValueError:
        raise ValueError(f"Invalid meeting datetime format: {meeting_date_time}")

    payload = {
        "credential": credential,
        "summary": meet_title,
        "description": description,
        "duration_minutes": duration,
        "impersonate_user": creator_mail_id,
        "user_mails": attendees_list,
        "meeting_datetime": meeting_date_time,
    }

    # Send the request to the Google Meet API
    response = send_authorized_core_request(
        payload, "POST", "chatnext_core.clients.google_client.generate_google_meet_link"
    )

    if response.status_code != 200:
        error_message = response.text or "An error occurred while generating the Google Meet link."
        raise Exception(f"Error {response.status_code}: {error_message}")

    meet_link = response.json().get("message")

    meet_link_variable = node_data.get("answer_var")
    variables[meet_link_variable] = meet_link

    return {action_return_keys.result: meet_link}
