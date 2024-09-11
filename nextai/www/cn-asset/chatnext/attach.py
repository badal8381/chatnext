import json
from os import path
from urllib.parse import urlparse

import frappe


def get_context(context):
    json_file_path = path.join(
        path.dirname(__file__), '../../../..', "package.json"
    )
    f = open(json_file_path, "r")
    package_json_data = f.read()
    f.close()

    package_json_dict = json.loads(package_json_data)
    chatnext_ui_version = package_json_dict.get("dependencies", {}).get("chatnext-ui", {})

    request_url = frappe.request.url
    url = urlparse(request_url)

    chatnext_app_origin = url.scheme + '://' + url.hostname
    if url.port:
        chatnext_app_origin += ':' + str(url.port)

    context['chatnext_ui_version'] = chatnext_ui_version
    context['chatnext_app_origin'] = chatnext_app_origin

    return context
