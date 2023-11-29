import json

from frappe.utils.safe_exec import safe_exec

from nextai.funnel.doctype.funnel_task import action_return_keys


# EXAMPLE CODE
# def returned_function(action_node, variables):
#     node_data = json.loads(action_node.data)
#     variables["test"] = "test_value" # updating/adding variable
#     variables.pop("test") # deleting variable
#     lead = frappe.get_doc("Lead", "CRM-LEAD-2023-00049")
#     lead.last_name = "test"
#     lead.save()

def exec_python(action_node, variables):
    node_data = json.loads(action_node.data)
    py_code = node_data["python_code"]
    _g, _l = safe_exec(py_code)
    returned_function = _g.get("returned_function")
    result = returned_function(action_node, variables)
    return {
        action_return_keys.result: result
    }
