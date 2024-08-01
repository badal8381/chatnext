import traceback

import frappe

from nextai.funnel.doctype.funnel_task import task_states, node_names
from nextai.funnel.doctype.funnel_task.awaiting_actions.wait_node import wait_node
from nextai.funnel.doctype.funnel_task.awaiting_actions.wait_till_date import (
    wait_till_date,
)
from nextai.funnel.doctype.funnel_task.utils.create_tasks_from_triggers import (
    create_tasks_from_triggers,
)
from nextai.funnel.doctype.funnel_task.utils.create_update_task import (
    update_task_status,
)
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import (
    get_action_node_from_id,
)
from nextai.funnel.doctype.funnel_task.utils.get_pending_tasks import (
    get_all_awaiting_tasks,
)
from nextai.funnel.doctype.funnel_task.utils.logger import debug


def get_cron_trigger_nodes(interval):
    values = {"interval": interval}
    nodes = frappe.db.sql(
        """
        SELECT *
        FROM `tabFunnel Definition`
        WHERE `element_type` = 'Trigger'
        and parenttype = 'Funnel Published'
        and parent in (
            select name from `tabFunnel Published`
            where published = 1
        )
        and type = 'cron_node'
        and JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.interval')) = %(interval)s
    """,
        values=values,
        as_dict=1,
    )
    return nodes


#  interval = monthly | weekly | daily | hourly | every_min
def execute_corn_triggers(interval):
    try:
        triggers = get_cron_trigger_nodes(interval)
        data = {"event": "cron", "interval": interval}
        create_tasks_from_triggers(triggers, data)
    except Exception as e:
        debug(str(e))


def resolve_timeout_awaiting_tasks():
    awaiting_tasks = get_all_awaiting_tasks()
    for task in awaiting_tasks:
        try:
            # execute task
            action_node = get_action_node_from_id(task.target_node_id)[0]

            if action_node.type == node_names.wait_node:
                wait_node(action_node, task)
            elif action_node.type == node_names.wait_till_date:
                wait_till_date(action_node, task)
        except Exception as e:
            exec_trace = traceback.format_exc()
            stack_trace = traceback.format_stack()
            update_task_status(
                task,
                task_states.FAILED,
                {"error": str(e), "exec_trace": exec_trace, "stack_trace": stack_trace},
            )


def every_month():
    execute_corn_triggers("every_month")


def every_week():
    execute_corn_triggers("every_week")


def every_day():
    execute_corn_triggers("every_day")


def every_hour():
    execute_corn_triggers("every_hour")


def every_minute():
    execute_corn_triggers("every_minute")
    resolve_timeout_awaiting_tasks()
