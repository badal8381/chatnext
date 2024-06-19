import json

from nextai.config.api import HOST_NAME
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)
from nextai.utils import send_authorized_core_request


def chatgpt_message(action_node, variables):
    node_data = json.loads(action_node.data)
    prompt = node_data["prompt"]
    system_prompt = node_data.get("system_prompt")

    prompt = format_with_variables(prompt, variables)
    payload = {
        "messages": [{"role": "user", "content": prompt}],
    }

    if system_prompt:
        system_prompt = format_with_variables(system_prompt, variables)
        payload["messages"].insert(0, {"role": "system", "content": system_prompt})

    # # create awaiting task
    headers = {
        "Content-Type": "application/json",
        "origin": HOST_NAME,
    }

    response = send_authorized_core_request(
        payload,
        "POST",
        "chatnext_core.clients.ai_client.text_answer",
        headers,
    ).json()

    reply = response["message"]
    variables["chatgpt_reply"] = reply

    return {}
