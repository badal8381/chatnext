import frappe
from datetime import datetime
import json

def fetch_approval_matrix(action_node, variables):
    node_data = json.loads(action_node.data)
    doctype = variables.get("doctype")
    docname = variables.get("docname")

    if not doctype or not docname:
        return {"matching_rules": []}

    try:
        doc = frappe.get_doc(doctype, docname)
    except:
        return {"matching_rules": []}

    rules = frappe.get_all(
        "Approval Policy Matrix",
        filters={"target_doctype": doctype, "is_active": 1},
        fields=["name", "matrix_name", "priority_level"],
        order_by="priority_level asc"
    )

    matching_rules = []

    for rule in rules:
        try:
            rule_doc = frappe.get_doc("Approval Policy Matrix", rule.name)
            conditions = rule_doc.approval_rule_condition
            matched_conditions = []

            for cond in conditions:
                target_type = cond.target_type
                field_name = cond.field_name
                operator = cond.operator or "="
                expected_value = cond.value
                actual_value = None

                # Resolve actual_value from doc or linked doc
                if target_type == "doc":
                    actual_value = doc.get(field_name)
                else:
                    linked_doc = resolve_linked_doc(doc, target_type)
                    if linked_doc:
                        actual_value = linked_doc.get(field_name)

                if actual_value is None:
                    matched_conditions.append(False)
                    continue

                # Field-to-field condition support
                if isinstance(expected_value, str) and expected_value.startswith("field:"):
                    compare_field = expected_value.replace("field:", "").strip()
                    expected_value = doc.get(compare_field)

                if evaluate_condition(actual_value, expected_value, operator):
                    matched_conditions.append(True)
                else:
                    matched_conditions.append(False)

            if conditions:
                join_types = [c.join_type or "AND" for c in conditions]
                if "OR" in join_types:
                    if any(matched_conditions):
                        matching_rules.append(rule)
                else:
                    if all(matched_conditions):
                        matching_rules.append(rule)
        except:
            continue

    return {"matching_rules": matching_rules}

def resolve_linked_doc(main_doc, link_fieldname):
    try:
        link_field_value = main_doc.get(link_fieldname)
        if not link_field_value:
            return None

        field_meta = main_doc.meta.get_field(link_fieldname)
        if not field_meta or field_meta.fieldtype != "Link":
            return None

        linked_doctype = field_meta.options
        return frappe.get_doc(linked_doctype, link_field_value)
    except:
        return None

def evaluate_condition(actual, expected, operator):
    try:
        if operator == "=":
            return str(actual) == str(expected)
        elif operator == "!=":
            return str(actual) != str(expected)
        elif operator == ">":
            return float(actual) > float(expected)
        elif operator == "<":
            return float(actual) < float(expected)
        elif operator == ">=":
            return float(actual) >= float(expected)
        elif operator == "<=":
            return float(actual) <= float(expected)
        elif operator == "in":
            return str(actual) in expected.split(",")
        elif operator == "not in":
            return str(actual) not in expected.split(",")
        elif operator == "like":
            return expected.lower() in str(actual).lower()
        elif operator == "not like":
            return expected.lower() not in str(actual).lower()
        elif operator == "between":
            if ":" not in expected:
                return False
            start, end = expected.split(":")
            try:
                actual_dt = datetime.strptime(str(actual), "%Y-%m-%d")
                start_dt = datetime.strptime(start.strip(), "%Y-%m-%d")
                end_dt = datetime.strptime(end.strip(), "%Y-%m-%d")
                return start_dt <= actual_dt <= end_dt
            except:
                try:
                    return float(start.strip()) <= float(actual) <= float(end.strip())
                except:
                    return False
    except:
        return False
