import json
import uuid

import frappe

from nextai.funnel.doctype.funnel_task import task_states, action_return_keys
from nextai.funnel.doctype.funnel_task.utils.create_update_task import (
    update_task_status,
)
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)


def chatnext_assistant_question_single_choice(action_node, variables):
    action_data = json.loads(action_node.data)

    session = variables.get("session_id")
    user_id = variables.get("user_id")

    question = action_data.get("question")
    question = format_with_variables(question, variables)

    options = action_data.get("options")

    conversation = frappe.get_doc(
        {
            "doctype": "CNA Conversation",
            # TODO: change to pending add the code to handle it (also frontend)
            "status": "default",
            "user": user_id,
            "session": session,
            "id": str(uuid.uuid4()),
            "author": "Bot",
            "message_type": "Single Choice",
            "message": json.dumps({"question": question, "options": options}),
        }
    )
    conversation.insert()

    task_name = variables["task_name"]
    update_task_status(task_name, status=task_states.AWAITING_TRIGGER)

    return {
        action_return_keys.skip_task_creation: True,
        action_return_keys.skip_task_update: True,
    }
