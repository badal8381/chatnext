import frappe

from nextai.funnel.doctype.funnel_task.utils.executable_trigger_nodes import (
    get_executable_trigger_nodes,
)


# nextai.funnel.doctype.funnel_task.assistant_api.get_assistant_messages
@frappe.whitelist(allow_guest=True)
def get_assistant_messages(session_id):
    user_id = frappe.session.user
    filters = [
        ["session", "=", session_id],
    ]
    or_filters = [
        ["user", "=", user_id],
        ["show_in_chat_history", "=", 1]
    ]
    return frappe.get_all(
        "CNA Conversation",
        filters=filters,
        or_filters=or_filters,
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


# nextai.funnel.doctype.funnel_task.assistant_api.get_chatnext_assistant_private_doc_trigger_list
@frappe.whitelist()
def get_chatnext_assistant_private_doc_trigger_list(
        doctype: str,
):
    values = {"doctype": doctype}

    # TODO reduce un necessary json extract
    nodes = frappe.db.sql(
        """
            SELECT *, JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.name_of_action')) as name_of_action,
            JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.button_label')) as button_label,
            (SELECT funnel FROM `tabFunnel Published` WHERE name = `tabFunnel Definition`.parent) AS funnel_name
            FROM `tabFunnel Definition`
            WHERE `element_type` = 'Trigger' 
            AND parenttype = 'Funnel Published' 
            AND parent IN (
                SELECT name 
                FROM `tabFunnel Published`
                WHERE published = 1
            )
            AND type = 'chatnext_assistant_trigger'
            AND JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.page_type')) ='doctype' 
            and JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.doctype')) = %(doctype)s
            and JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.show_as_button')) = 'true'
        """,
        values=values,
        as_dict=1,
    )
    return get_executable_trigger_nodes(nodes)


# nextai.funnel.doctype.funnel_task.assistant_api.get_chatnext_assistant_private_triggers_doctype_list
@frappe.whitelist()
def get_chatnext_assistant_private_triggers_doctype_list():
    nodes = frappe.db.sql(
        """
            SELECT *, JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.doctype')) as doctype_name
            FROM `tabFunnel Definition`
            WHERE `element_type` = 'Trigger' 
            AND parenttype = 'Funnel Published' 
            AND parent IN (
                SELECT name 
                FROM `tabFunnel Published`
                WHERE published = 1
            )
            AND type = 'chatnext_assistant_trigger'
            AND JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.page_type')) ='doctype'
        """,
        values={},
        as_dict=1,
    )
    return list(
        set([node["doctype_name"] for node in get_executable_trigger_nodes(nodes)])
    )


# nextai.funnel.doctype.funnel_task.assistant_api.get_chatnext_assistant_public_trigger_list
@frappe.whitelist(allow_guest=True)
def get_chatnext_assistant_public_trigger_list():
    # TODO: optimize this query
    nodes = frappe.db.sql(
        """
            SELECT name, id, parent, JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.name_of_action')) as name_of_action,
             (SELECT funnel FROM `tabFunnel Published` WHERE name = `tabFunnel Definition`.parent) AS funnel_name
            FROM `tabFunnel Definition`
            WHERE `element_type` = 'Trigger' 
            AND parenttype = 'Funnel Published' 
            AND parent IN (
                SELECT name 
                FROM `tabFunnel Published`
                WHERE published = 1
            )
            AND type = 'chatnext_assistant_public_trigger'
        """,
        values={},
        as_dict=1,
    )
    return nodes
