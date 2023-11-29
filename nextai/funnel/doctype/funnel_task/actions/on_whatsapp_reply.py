from nextai.funnel.doctype.funnel_task import action_return_keys, task_states
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task


def on_whatsapp_reply(action_node, variables):
    if not variables.get("whatsapp_contact"):
        raise Exception("No whatsapp contact found in variables")

    task_name = variables["task_name"]
    workflow_name = variables["workflow_name"]
    # create awaiting task
    create_new_task(workflow_name, action_node.id, action_node.id, task_name, status=task_states.AWAITING_TRIGGER)

    return {
        action_return_keys.skip_task_creation: True,
    }
