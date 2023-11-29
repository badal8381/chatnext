from nextai.funnel.doctype.funnel_task import action_return_keys, task_states
from nextai.funnel.doctype.funnel_task.actions.send_message_whatsapp import send_message_whatsapp
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task


def whatsapp_question_single_choice(action_node, variables):
    return_data = send_message_whatsapp(action_node, variables)  # move the code here if the node is deleted

    task_name = variables["task_name"]
    workflow_name = variables["workflow_name"]
    create_new_task(workflow_name, action_node.id, action_node.id, task_name, status=task_states.AWAITING_TRIGGER)

    return {
        **return_data,
        action_return_keys.skip_task_creation: True,
    }
