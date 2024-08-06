import frappe


# nextai.funnel.doctype.funnel_task.assistant_api.get_assistant_messages
@frappe.whitelist(allow_guest=True)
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


# nextai.funnel.doctype.funnel_task.assistant_api.get_assistant_session_info
@frappe.whitelist(allow_guest=True)
def get_assistant_session_info(session_id):
    user_id = frappe.session.user
    values = {
        "user_id": user_id,
        "session_id": session_id,
    }
    workflows = frappe.db.sql(
        """
            SELECT
                name, status
            FROM
                `tabFunnel Workflow`
            WHERE
                JSON_UNQUOTE(JSON_EXTRACT(`variables`, '$.session_id')) = %(session_id)s and
                JSON_UNQUOTE(JSON_EXTRACT(`variables`, '$.user_id')) = %(user_id)s
            order by creation desc
            limit 1
        """,
        values=values,
        as_dict=1,
    )

    if not len(workflows):
        return {"awaiting_task_count": 0}
    workflow = workflows[0]
    values = {
        "workflow_id": workflow.name,
    }
    awaiting_counts = frappe.db.sql(
        """
            SELECT
                count(*) as count
            FROM
                `tabFunnel Task`
            WHERE
                execution_status =  'awaiting_trigger' and
                workflow = %(workflow_id)s
            limit 1
        """,
        values=values,
        as_dict=1,
    )
    awaiting_count = awaiting_counts[0].count
    return {"workflow": workflow, "awaiting_task_count": awaiting_count}
