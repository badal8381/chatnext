import frappe

from nextai.funnel.doctype.funnel_task import task_states


# priority can be 0, 1 or 2
def get_all_pending_tasks(order_by="creation", desc=0, priority=1):
    values = {
        "execution_status": task_states.PENDING,
        "order_by": order_by,
        "desc": "desc" if desc else "",
        "priority": priority,
    }
    tasks = frappe.db.sql(
        """
        SELECT *
        FROM `tabFunnel Task` AS ft
        WHERE
            execution_status = %(execution_status)s
            AND trigger_after <= NOW() + INTERVAL 1 SECOND
            AND EXISTS (
                SELECT 1
                FROM `tabFunnel Workflow` AS fw
                WHERE
                    fw.name = ft.workflow
                    AND (
                        fw.priority IS NULL
                        OR fw.priority = %(priority)s
                    )
            )
        ORDER BY
            %(order_by)s %(desc)s
    """,
        values=values,
        as_dict=1,
    )
    return tasks


def get_all_awaiting_tasks(order_by="creation", desc=0):
    values = {
        "execution_status": task_states.AWAITING_TRIGGER,
        "order_by": order_by,
        "desc": "desc" if desc else "",
    }
    tasks = frappe.db.sql(
        """
        SELECT
            *
        FROM
            `tabFunnel Task`
        WHERE
            execution_status = %(execution_status)s and
            trigger_after <= now() + INTERVAL 1 SECOND
        ORDER BY
            %(order_by)s %(desc)s
    """,
        values=values,
        as_dict=1,
    )
    return tasks
