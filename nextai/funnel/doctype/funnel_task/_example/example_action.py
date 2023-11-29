import json

from nextai.funnel.doctype.funnel_task import action_return_keys


# task data -> output from previous action or trigger
# action_node -> action node from funnel definition
def example_action(action_node, variables):
    node_data = json.loads(action_node.data)  # data from form.io form
    src_doc = variables['doc']

    # do your things -- start
    print("example_action -> node data:", node_data)
    result_overrides = {
        "example": "example",
        "doc_example_name": src_doc.get("name"),
    }
    # do your things -- end

    return {
        # result is to be used as inout of next action(s) in the chain
        action_return_keys.result: {  # or simply "result"
            "variables": variables,
            **result_overrides
        }
    }
