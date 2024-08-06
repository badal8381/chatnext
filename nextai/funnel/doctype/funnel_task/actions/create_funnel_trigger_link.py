import json
import uuid

import frappe

from nextai.config.api import HOST_NAME
from nextai.funnel.doctype.funnel_task import action_return_keys
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)


def get_funnel_defination_id(funnel_name):
    # Fetch the latest record based on creation date
    latest_funnel_published_record = frappe.get_all(
        "Funnel Published",
        filters={"funnel": funnel_name, "published": 1},
        fields=["name"],
        order_by="creation desc",
        limit=1,
    )

    if latest_funnel_published_record:

        doc = frappe.get_doc("Funnel Published", latest_funnel_published_record[0].name)
        child_table = doc.get("funnel_definition")
        for child in child_table:
            if child.type == "chatnext_assistant_public_trigger":

                return child.name
    return None


def create_funnel_trigger_link(action_node, variables):
    node_data = json.loads(action_node.data)

    variables_info = node_data.get("variablesJson")
    funnel_name = node_data.get("selectFunnel")
    multiple_usage = node_data.get("multiple_usage")
    variable_to_store_url = node_data.get("variable")
    if variables_info:
        variables_info = format_with_variables(variables_info, variables)
    funnel_definition = get_funnel_defination_id(funnel_name)

    funnel_definition = format_with_variables(funnel_definition, variables)

    new_doc = frappe.new_doc("CN Link Funnel Trigger")
    new_doc.assistant_trigger_id = str(uuid.uuid4())
    new_doc.execution_count = 0
    if variables_info:
        new_doc.variables = json.loads(variables_info)
    new_doc.multiple_usage = 1 if multiple_usage else 0
    new_doc.funnel_definition = funnel_definition
    new_doc.insert()
    url = HOST_NAME + "/chatnext_assistant?trigger=" + new_doc.assistant_trigger_id
    variables[variable_to_store_url] = url
    return {action_return_keys.result: url}
