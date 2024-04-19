import json


def ai_assistant_question(action_node, variables):
    node_data = json.loads(action_node.data)
    thread_id = variables.get("thread_id")
    # send message to the thread
    return {}
