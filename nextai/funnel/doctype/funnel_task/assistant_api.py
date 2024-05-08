import frappe


# nextai.funnel.doctype.funnel_task.assistant_api.get_assistant_messages
@frappe.whitelist()
def get_assistant_messages(session_id):
    user_id = frappe.session.user
    return frappe.get_all(
        "CNA Conversation",
        filters={"session": session_id, "user": user_id},
        fields=[
            "name",
            "creation",
            "status",
            "id",
            "session",
            "user",
            "author",
            "message_type",
            "message",
        ],
        order_by="creation",
    )


@frappe.whitelist()
def get_assigned_tasks():
    # get tasks
    values = {
        "user_id": f"%{frappe.session.user}%",
    }
    tasks = frappe.db.sql(
        """
        SELECT name, subject, project, _assign
        FROM `tabTask`
        WHERE `_assign` like %(user_id)s    
        """,
        values=values,
        as_dict=1,
    )
    return tasks
