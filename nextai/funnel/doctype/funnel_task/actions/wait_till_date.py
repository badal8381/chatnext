import json
from datetime import datetime, timedelta

from nextai.funnel.doctype.funnel_task import action_return_keys, task_states
from nextai.funnel.doctype.funnel_task.utils.create_update_task import (
    update_task_status,
)
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)


def wait_till_date(action_node, variables):
    node_data = json.loads(action_node.data)

    task_name = variables["task_name"]

    target_date = node_data["target_date"]
    target_date = format_with_variables(target_date, variables)
    execute_at = node_data["execute_at"]
    days = node_data.get("days", 0)
    if execute_at == "same_day":
        days = 0
    elif execute_at == "days_before":
        days = -days

    execution_time = datetime.strptime(target_date, "%m/%d/%Y") + timedelta(days)

    update_task_status(
        task_name,
        task_states.AWAITING_TRIGGER,
        {
            "execution_time": execution_time,
            "days": days,
            "execute_at": execute_at,
            "target_date": target_date,
            "current_time": datetime.now(),
        },
        {"trigger_after": execution_time},
    )

    return {
        action_return_keys.skip_task_creation: True,
        action_return_keys.skip_task_update: True,
    }
