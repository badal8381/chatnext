import json

import frappe


# always keep the execution time as less possible no db or api calls after first line
def update_workflow(workflow_name, variables=None):
    workflow_doc = frappe.get_doc("Funnel Workflow", workflow_name)
    if variables:
        updated_variables = {
            **frappe.parse_json(workflow_doc.variables or "{}"),
            **variables
        }
        workflow_doc.variables = json.dumps(updated_variables, default=str)
        workflow_doc.save(ignore_permissions=True)
        frappe.db.commit()
    return workflow_doc
