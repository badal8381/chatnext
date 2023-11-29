import json
import re

import frappe

from nextai.funnel.doctype.funnel_task import action_return_keys
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables


def var_filter(action_node, variables):
    node_data = json.loads(action_node.data)
    src_doc = variables['doc']
    doc = frappe.get_doc(src_doc["doctype"], src_doc["name"])
    target_handle_id = "yes"

    for filter in node_data["filters"]:
        variable = filter.get("variable")
        if variable:
            variable = format_with_variables(variable, variables)
        match = filter.get("match")
        value = filter.get("value")
        if value:
            value = format_with_variables(value, variables)

        if match == "equals":
            if str(doc.get(variable)).strip() != str(value).strip():
                target_handle_id = "no"
                break
        elif match == "not_equals":
            if str(doc.get(variable)).strip() == str(value).strip():
                target_handle_id = "no"
                break
        elif match == "contains":
            if str(value) not in str(doc.get(variable)):
                target_handle_id = "no"
                break
        elif match == "not_contains":
            if str(value) in str(doc.get(variable)):
                target_handle_id = "no"
                break
        elif match == "regex":
            try:
                if not re.compile(value).match(str(doc.get(variable))):
                    target_handle_id = "no"
                    break
            except Exception as e:
                raise Exception("Invalid regex (" + value + ") in filter, " + str(e))
        elif match == "is_set":
            if not doc.get(variable) and str(doc.get(variable)) != "0":
                target_handle_id = "no"
                break
        elif match == "is_not_set":
            if doc.get(variable) or str(doc.get(variable)) == "0":
                target_handle_id = "no"
                break
        else:
            raise Exception("Invalid match type in filter: " + str(match))

    return {
        action_return_keys.result: {
            "variables": variables,
            "filter_result": {
                "filter_result": target_handle_id,
                "filters": node_data["filters"]
            }
        },
        action_return_keys.source_handle_id: target_handle_id
    }
