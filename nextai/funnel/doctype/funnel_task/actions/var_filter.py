import copy
import json
import re

from frappe.utils.safe_exec import safe_exec

from nextai.funnel.doctype.funnel_task import action_return_keys
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables


def exec_py_exp(py_exp, variables):
    py_exp = py_exp.replace('\n', '\n  ')
    py_exp = "def expression_function(variables):\n  frappe = None\n  " + py_exp
    _g, _l = safe_exec(py_exp)
    expression_function = _g.get("expression_function")
    variables = copy.deepcopy(variables)
    result = expression_function(variables)
    return True if result else False


def var_filter(action_node, variables):
    node_data = json.loads(action_node.data)
    target_handle_id = "yes"
    if node_data.get("use_python_expression"):
        py_expr = node_data["expression"]
        passed = exec_py_exp(py_expr, variables)
        if not passed:
            target_handle_id = "no"
        return {
            action_return_keys.result: target_handle_id,
            action_return_keys.source_handle_id: target_handle_id
        }

    for filter in node_data["filters"]:
        variable = filter.get("variable")
        match = filter.get("match")
        value = filter.get("value")
        if variable:
            variable = format_with_variables(variable, variables)
        if value:
            value = format_with_variables(value, variables)

        if match == "equals":
            if str(variable).strip() != str(value).strip():
                target_handle_id = "no"
                break
        elif match == "not_equals":
            if str(variable).strip() == str(value).strip():
                target_handle_id = "no"
                break
        elif match == "contains":
            if str(value) not in str(variable):
                target_handle_id = "no"
                break
        elif match == "not_contains":
            if str(value) in str(variable):
                target_handle_id = "no"
                break
        elif match == "regex":
            try:
                if not re.compile(value).match(str(variable)):
                    target_handle_id = "no"
                    break
            except Exception as e:
                raise Exception("Invalid regex (" + value + ") in filter, " + str(e))
        # elif match == "is_set":
        #     if not variable and str(variable) != "0":
        #         target_handle_id = "no"
        #         break
        # elif match == "is_not_set":
        #     if variable or str(variable) == "0":
        #         target_handle_id = "no"
        #         break
        else:
            raise Exception("Invalid match type in filter: " + str(match))

    return {
        action_return_keys.result: target_handle_id,
        action_return_keys.source_handle_id: target_handle_id
    }
