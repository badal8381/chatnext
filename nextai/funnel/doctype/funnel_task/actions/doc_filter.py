import json
import re

import frappe

from nextai.funnel.doctype.funnel_task import action_return_keys


def doc_filter(action_node, task_data):
    node_data = json.loads(action_node.data)
    src_doc = task_data['doc']
    doc = frappe.get_doc(src_doc["doctype"], src_doc["name"])
    target_handle_id = "yes"

    for filter in node_data["filters"]:
        field = filter.get("field")
        match = filter.get("match")
        select = filter.get("select")
        select_data = filter.get("select_data")
        value = filter.get("value")

        if select:
            value = select_data

        if match == "equals":
            if str(doc.get(field)).strip() != str(value).strip():
                target_handle_id = "no"
                break
        elif match == "not_equals":
            if str(doc.get(field)).strip() == str(value).strip():
                target_handle_id = "no"
                break
        elif match == "contains":
            if str(value) not in str(doc.get(field)):
                target_handle_id = "no"
                break
        elif match == "not_contains":
            if str(value) in str(doc.get(field)):
                target_handle_id = "no"
                break
        elif match == "regex":
            try:
                if not re.compile(value).match(str(doc.get(field))):
                    target_handle_id = "no"
                    break
            except Exception as e:
                raise Exception("Invalid regex (" + value + ") in filter, " + str(e))
        elif match == "is_set":
            if not doc.get(field) and str(doc.get(field)) != "0":
                target_handle_id = "no"
                break
        elif match == "is_not_set":
            if doc.get(field) or str(doc.get(field)) == "0":
                target_handle_id = "no"
                break
        else:
            raise Exception("Invalid match type in filter: " + str(match))

    return {
        action_return_keys.result: {
            **task_data,
            "filter_result": {
                "filter_result": target_handle_id,
                "filters": node_data["filters"]
            }
        },
        action_return_keys.source_handle_id: target_handle_id
    }
