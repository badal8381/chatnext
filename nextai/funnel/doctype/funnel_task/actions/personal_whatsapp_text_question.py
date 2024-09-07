from nextai.funnel.doctype.funnel_task import task_states
from nextai.funnel.doctype.funnel_task.actions.personal_whatsapp_send_message import (
    personal_whatsapp_send_message,
)
from nextai.funnel.doctype.funnel_task.utils.create_update_task import (
    update_task_status,
)


def personal_whatsapp_text_question(action_node, variables):
    task_name = variables["task_name"]
    personal_whatsapp_send_message(action_node, variables)
    update_task_status(
        task_name,
        task_states.AWAITING_TRIGGER,
    )
    return {"skip_task_creation": True, "skip_task_update": True}
