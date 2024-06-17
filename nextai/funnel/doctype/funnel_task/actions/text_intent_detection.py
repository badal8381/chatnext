import json

from nextai.funnel.doctype.funnel_task import action_return_keys
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables
from nextai.utils import send_authorized_core_request


def text_intent_detection(action_node, variables):
    node_data = json.loads(action_node.data)
    text_data = format_with_variables(node_data["text"], variables)
    intent_list = [intent.get("intent") for intent in node_data["intent_list"] if intent.get("intent")]

    # send api request to detect intent
    selected_intent = "__"
    score = None

    intent_response = send_authorized_core_request({
        "message": text_data,
        "intents": intent_list,
        "threshold": node_data.get("threshold") or 0.6
    }, "POST", "chatnext_core.models.intent.detect_intent", {
        "Content-Type": "application/json"
    })

    if intent_response:
        intent_response = intent_response.json()
        if intent_response and intent_response.get("message") and intent_response.get("message").get("payload"):
            if intent_response.get("message").get("score"):
                score = intent_response.get("message").get("score")
            if intent_response.get("message").get("payload").get("intent"):
                selected_intent = intent_response.get("message").get("payload").get("intent")
        else:
            selected_intent = "__"

    return {
        action_return_keys.source_handle_id: selected_intent,
        action_return_keys.result: {
            "response": intent_response,
            "intent": selected_intent if selected_intent != "__" else None,
            "score": score
        }
    }
