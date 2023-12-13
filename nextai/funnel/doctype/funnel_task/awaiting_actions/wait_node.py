from nextai.funnel.doctype.funnel_task import task_states
from nextai.funnel.doctype.funnel_task.funnel_task import queue_execute_pending_tasks
from nextai.funnel.doctype.funnel_task.utils.create_update_task import update_task_status, create_new_task
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import get_next_action_nodes


def wait_node(action_node, task):
    workflow_name = task.workflow

    connected_nodes = get_next_action_nodes(action_node.id)
    for next_node in connected_nodes:
        create_new_task(workflow_name, next_node.id, action_node.id, task.name)
    if len(connected_nodes) > 1:
        queue_execute_pending_tasks()
    update_task_status(task, task_states.COMPLETED)
