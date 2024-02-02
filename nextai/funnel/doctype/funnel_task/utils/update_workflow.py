import json

import frappe


# always keep the execution time as less possible no db or api calls after first line
def update_workflow(workflow_name, variables=None, status=None):
    if variables:
        prev_variables = frappe.db.get_value("Funnel Workflow", workflow_name, 'variables')
        updated_variables = {
            **frappe.parse_json(prev_variables or "{}"),
            **variables
        }
        variables_str = json.dumps(updated_variables, default=str)
        frappe.db.set_value("Funnel Workflow", workflow_name, "variables", variables_str)

    if status:
        frappe.db.set_value("Funnel Workflow", workflow_name, "status", status)

    if status or variables:
        frappe.db.commit()
