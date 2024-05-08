import json

import requests

from nextai.funnel.doctype.funnel_task import action_return_keys
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)


def call_api(action_node, variables):
    node_data = json.loads(action_node.data)
    api_url = node_data["api_url"]
    method = node_data["method"]
    payload = node_data.get("payload")
    headers = node_data.get("headers")

    api_url = format_with_variables(api_url, variables)
    if payload:
        payload = format_with_variables(payload, variables)
        json.loads(payload)
    if headers:
        headers = format_with_variables(headers, variables)
        headers = json.loads(headers)
    else:
        headers = {}

    response = requests.request(method, api_url, headers=headers, data=payload)

    returned_data = None
    try:
        returned_data = response.json()
    except:
        returned_data = response.text

    variable_path = node_data.get("variable_path")
    if variable_path:
        variables[variable_path] = returned_data
    return {
        action_return_keys.result: {
            "data": returned_data,
            "c": response.status_code,
            "payload": payload,
        }
    }
