import frappe


def get_executable_tasks(workflow_name):
    values = {
        'workflow_name': workflow_name
    }
    tasks = frappe.db.sql("""
            select *
                   from `tabFunnel Task`
                   where execution_status != 'completed'
                     and execution_status != 'cancelled'
                     and execution_status != 'failed'
                  and workflow = %(workflow_name)s
    """, values=values, as_dict=1)
    return tasks


def stop_current_workflow(action_node, variables):
    executable_tasks = get_executable_tasks(variables["workflow_name"])
    for task in executable_tasks:
        task_doc = frappe.get_doc("Funnel Task", task.get("name"))
        task_doc.execution_status = "cancelled"
        task_doc.save()

    workflow_doc = frappe.get_doc("Funnel Workflow", variables["workflow_name"])
    workflow_doc.status = "stopped"
    workflow_doc.save()

    return {}
