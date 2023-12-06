import frappe

from nextai.funnel.doctype.funnel_task.utils.create_tasks_from_triggers import create_tasks_from_triggers
from nextai.funnel.doctype.funnel_task.utils.logger import debug


def get_cron_trigger_nodes(interval):
    values = {
        'interval': interval
    }
    nodes = frappe.db.sql("""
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
    """, values=values, as_dict=1)
    return nodes


#  interval = monthly | weekly | daily | hourly | every_min
def execute_corn_triggers(interval):
    try:
        triggers = get_cron_trigger_nodes(interval)
        data = {
            "event": "cron",
            "interval": interval
        }
        create_tasks_from_triggers(triggers, data)
    except Exception as e:
        debug(str(e))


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
