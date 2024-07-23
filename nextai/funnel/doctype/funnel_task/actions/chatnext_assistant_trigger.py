import json
import uuid

import frappe

from nextai.funnel.doctype.funnel_task import action_return_keys, task_states
from nextai.funnel.doctype.funnel_task.utils.create_update_task import (
    create_new_task,
)

true = True
false = False

get_docname_question = {
    "components": [
        {
            "label": "Select Doc",
            "widget": "choicesjs",
            "tableView": true,
            "dataSrc": "url",
            "data": {
                "url": "/api/resource/{{data.doctype}}?limit=0",
                "headers": [{"key": "", "value": ""}],
            },
            "dataType": "string",
            "idPath": "name",
            "valueProperty": "name",
            "template": "<span>{{ item.name }}</span>",
            "validate": {"required": true},
            "validateWhenHidden": false,
            "key": "docname",
            "type": "select",
            "selectValues": "data",
            "disableLimit": false,
            "noRefreshOnScroll": false,
            "input": true,
        },
        {
            "type": "button",
            "label": "Submit",
            "key": "submit",
            "disableOnInvalid": true,
            "input": true,
            "tableView": false,
        },
    ]
}


def chatnext_assistant_trigger(action_node, variables):
    session = variables.get("session_id")
    user_id = variables.get("user_id")

    conversation = frappe.get_doc(
        {
            "doctype": "CNA Conversation",
            "status": "pending",
            "user": user_id,
            "session": session,
            "id": str(uuid.uuid4()),
            "author": "Bot",
            "message_type": "Form",
            "message": json.dumps(
                {
                    "form": get_docname_question,
                    "prefill_data": {
                        "doctype": variables.get("doctype"),
                    },
                },
                indent=2,
                default=str,
            ),
        }
    )
    conversation.insert()

    create_new_task(
        variables.get("workflow"),
        action_node.id,
        action_node.id,
        "",
        task_info={
            "triggered_by": "ai for docname input",
        },
        status=task_states.AWAITING_TRIGGER,
        target_node_name=action_node.type,
        target_node=action_node,
    )

    return {
        action_return_keys.skip_task_creation: True,
        action_return_keys.skip_task_update: True,
    }
