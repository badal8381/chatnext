import json

from frappe.utils.safe_exec import safe_exec

from nextai.funnel.doctype.funnel_task import action_return_keys


def exec_py_exp(py_exp, variables):
    py_exp = py_exp.replace('\n', '\n  ')
    py_exp = "def returned_function(variables):\n  " + py_exp
    _g, _l = safe_exec(py_exp)
    returned_function = _g.get("returned_function")
    return returned_function(variables)


def exec_python(action_node, variables):
    node_data = json.loads(action_node.data)
    py_code = node_data["python_code"]
    result = exec_py_exp(py_code, variables)
    return {
        action_return_keys.result: result
    }
