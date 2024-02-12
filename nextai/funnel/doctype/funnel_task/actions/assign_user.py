import json
import frappe
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables

def set_assign_user(action_node, variables):
    node_data = json.loads(action_node.data)
    
    doctype = node_data.get("select_doctype")
    docname = node_data.get("name")
    assigned_user = node_data.get("user_id")

    if docname and doctype and assigned_user:
        docname = format_with_variables(docname, variables)
        assigned_user = format_with_variables(assigned_user, variables)
                
        add_function = frappe.get_attr("frappe.desk.form.assign_to.add")
        add_function({
            "assign_to": [assigned_user],
            "doctype": doctype,
            "name": docname,
            "description": f"Assignment for {doctype} {docname}",
        })
    return {}    
