import json
from datetime import datetime, timedelta

from nextai.funnel.doctype.funnel_task import action_return_keys, task_states
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task


def wait_node(action_node, variables):
    node_data = json.loads(action_node.data)

    task_name = variables["task_name"]
    workflow_name = variables["workflow_name"]
    execution_time = datetime.now() + timedelta(0, node_data["minutes"] * 60)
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
