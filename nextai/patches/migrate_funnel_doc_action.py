import frappe


def get_status(status):
    match status:
        case 'pending':
            return "Open"
        case 'completed':
            return "Closed"


def update_allocation(todo_doc, user_role):
    if frappe.db.exists("User", user_role):
        todo_doc.allocated_to = user_role
    else:
        todo_doc.role = user_role


def execute():
    funnel_doc_actions = frappe.get_all("CN Doc Funnel Actions", fields=["*"])
    for action_doc in funnel_doc_actions:
        try:
            new_todo_doc = frappe.new_doc("ToDo")
            new_todo_doc.description = f"Action Required for {action_doc.doc_type} {action_doc.doc_name}"
            new_todo_doc.custom_approval_type = "Multi Actions"
            new_todo_doc.reference_type = action_doc.doc_type
            new_todo_doc.reference_name = action_doc.doc_name
            new_todo_doc.status = get_status(action_doc.status)
            new_todo_doc.custom_funnel_task = action_doc.task
            new_todo_doc.custom_doctype_actions = action_doc.options_data
            new_todo_doc.custom_open_chatnext_assistant_on_action = action_doc.open_chatnext_assistant
            update_allocation(new_todo_doc, action_doc.user_role)
            new_todo_doc.save()
        except:
            pass
