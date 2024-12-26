import json
from datetime import datetime, timedelta

from nextai.funnel.doctype.funnel_task import action_return_keys, task_states
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables


def wait_node(action_node, variables):
    node_data = json.loads(action_node.data)

    task_name = variables["task_name"]
    workflow_name = variables["workflow_name"]
    minutes = str(node_data.get("minutes", '0'))
    minutes = format_with_variables(minutes, variables)
    minutes = float(minutes)
    execution_time = datetime.now() + timedelta(0, minutes * 60)
    create_new_task(
        workflow_name,
        action_node.id,
        action_node.id,
        task_name,
        execution_time,
        status=task_states.AWAITING_TRIGGER,
    )

    return {
        action_return_keys.skip_task_creation: True,
    }
