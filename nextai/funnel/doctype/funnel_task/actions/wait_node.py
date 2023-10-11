import json
from datetime import datetime, timedelta

from nextai.funnel.doctype.funnel_task import action_return_keys


def wait_node(action_node, task_data):
    node_data = json.loads(action_node.data)
    return {
        action_return_keys.result: {
            **task_data
        },
        action_return_keys.execute_after: datetime.now() + timedelta(0, int(node_data["seconds"])),
    }
