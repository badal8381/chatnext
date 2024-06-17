import base64
import json
import mimetypes

import frappe

from nextai.funnel.doctype.funnel_task import action_return_keys
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)
from nextai.utils import send_authorized_core_request


def file_to_ocr(action_node, variables):
    node_data = json.loads(action_node.data)

    if (
        node_data.get("file_url_path") is None
        or node_data.get("file_url_path").strip() == ""
    ):
        raise Exception("No file path found in variables")

    uri_path = format_with_variables(node_data.get("file_url_path"), variables)

    file_path = get_absolute_path(uri_path)

    mime_type, _ = mimetypes.guess_type(file_path)

    with open(file_path, "rb") as file:
        file_content = file.read()

    base64_data = base64.b64encode(file_content).decode("utf-8")
    data_uri = f"data:{mime_type};base64,{base64_data}"

    host = frappe.get_site_config().get("host_name")
    payload = {
        "document_image_base64": data_uri,
    }

    # create awaiting task
    headers = {
        "Content-Type": "application/json",
        "origin": host or "http://127.0.0.1:8000",
    }

    response = send_authorized_core_request(
        payload,
        "POST",
        "chatnext_core.clients.ocr_client.file_to_ocr",
        headers,
    ).json()

    ocr_data = response["message"]
    ocr_path = node_data.get("ocr_variable")
    variables[ocr_path] = ocr_data

    return {action_return_keys.result: ocr_data}


def get_absolute_path(file_url):
    site_path = frappe.get_site_path()
    if "private" in file_url:
        file_path = site_path + file_url
    else:
        file_path = site_path + "/public" + file_url
    return file_path
