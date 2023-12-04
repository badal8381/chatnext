from os import path
import json
import base64
import frappe
import mimetypes

from nextai.utils import send_authed_core_request
from nextai.funnel.doctype.funnel_task import action_return_keys
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)


def file_to_ocr(action_node, variables):
    node_data = json.loads(action_node.data)

    if (
        node_data.get("file_url_path") is None
        or node_data.get("file_url_path").strip() == ""
    ):
        raise Exception("No file path found in variables")

    uri_path = format_with_variables(node_data.get("file_url_path"), variables)

    if variables["doc"].get("is_private", 0) == 1:
        file_path = frappe.get_site_path() + uri_path
    else:
        file_path = frappe.get_site_path("public") + uri_path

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

    response = send_authed_core_request(
        payload,
        "POST",
        "chatnext_core.clients.ocr_client.file_to_ocr",
        headers,
    ).json()

    ocr_data = response["message"]
    ocr_path = node_data.get("ocr_variable")
    variables[ocr_path] = ocr_data

    return {action_return_keys.result: {ocr_path: ocr_data, "file_path": uri_path}}
