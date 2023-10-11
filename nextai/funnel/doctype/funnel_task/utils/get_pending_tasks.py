import frappe

from nextai.funnel.doctype.funnel_task import task_states


def get_all_pending_tasks():
    values = {
        'execution_status': task_states.PENDING
    }
    tasks = frappe.db.sql("""
        SELECT
            *
        FROM
            `tabFunnel Task`
        WHERE
            execution_status = %(execution_status)s and
            trigger_after <= now() + INTERVAL 1 SECOND
    """, values=values, as_dict=1)
    return tasks
