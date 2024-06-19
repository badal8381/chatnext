import json

from nextai.config.api import HOST_NAME
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)
from nextai.utils import send_authorized_core_request


def chatgpt_multi_prompt(action_node, variables):
    node_data = json.loads(action_node.data)
    prompts = node_data["prompts"]
    system_prompt = node_data.get("system_prompt")
    extract_data = node_data.get("extract_data")
    extraction_prompt = node_data.get("extraction_prompt")
    isolate_extraction_prompt = node_data.get("isolate_extraction_prompt")

    messages = []
    if system_prompt:
        system_prompt = format_with_variables(system_prompt, variables)
        messages.append({"role": "system", "content": system_prompt})

    for prompt in prompts:
        prompt = prompt["prompt"]
        prompt = format_with_variables(prompt, variables)
        messages.append({"role": "user", "content": prompt})
        payload = {
            "messages": messages,
        }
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
        messages.append({"role": "assistant", "content": reply})
        variables["chatgpt_reply"] = reply

    if extract_data:
        extraction_prompt = format_with_variables(extraction_prompt, variables)
        if isolate_extraction_prompt:
            messages = []
        messages.append({"role": "user", "content": extraction_prompt})

        payload = {
            "messages": messages,
        }
        headers = {
            "Content-Type": "application/json",
            "origin": HOST_NAME,
        }
        response = send_authorized_core_request(
            payload,
            "POST",
            "chatnext_core.clients.ai_client.json_answer",
            headers,
        ).json()
        reply = response["message"]
        variables["chatgpt_response"] = json.loads(reply)
    return {}
