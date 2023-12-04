import json
import frappe

from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)
from nextai.utils import send_authed_core_request
from nextai.funnel.doctype.funnel_task import action_return_keys


def data_to_doc(action_node, variables):
    node_data = json.loads(action_node.data)

    if not node_data.get("doctype_data") or not node_data.get("doctype"):
        raise Exception("No data or doctype found in variables")

    doctype = node_data.get("doctype")
    option_data = node_data.get("doctype_data")
    data = format_with_variables(option_data, variables)

    fields = frappe.get_meta(doctype).fields
    meta = [
        # add mandatory if field is required
        f"{d.fieldname} {'(mandatory)' if d.reqd is True or d.reqd == 1 else ''}"
        + (
            " value one of ({})".format(d.options.replace("\n", ","))
            if d.fieldtype == "Select"
            else ""
        )
        for d in fields
        if (
            d.fieldtype
            not in [
                "Section Break",
                "Column Break",
                "Read Only",
                "Tab Break",
                "Button",
                "Link",
            ]
        )
    ]

    host = frappe.get_site_config().get("host_name")
    payload = {
        "data": data,
        "document_meta": ", ".join(meta),
        "doctype": doctype,
    }

    # # create awaiting task
    headers = {
        "Content-Type": "application/json",
        "origin": host or "http://127.0.0.1:8000",
    }

    response = send_authed_core_request(
        payload,
        "POST",
        "chatnext_core.clients.ai_client.create_doctype",
        headers,
    ).json()

    doc_info = response["message"]
    new_doc = frappe.new_doc(doctype)

    new_doc.update(json.loads(doc_info))
    new_doc.insert()

    if (
        node_data.get("doc_variable") is not None
        and node_data.get("doc_variable").strip() != ""
    ):
        ocr_path = node_data.get("doc_variable")
        variables[ocr_path] = new_doc.as_dict()

    return {action_return_keys.result: new_doc.as_dict()}
