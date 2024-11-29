from nextai.funnel.doctype.funnel_task.utils.can_execute_funnel import can_execute
from nextai.utils import is_admin_user


def get_executable_trigger_nodes(nodes):
    if is_admin_user():
        return nodes

    executable_trigger_nodes = []
    for node in nodes:
        # TODO: optimize this
        if can_execute(node.funnel_name):
            executable_trigger_nodes.append(node)

    return executable_trigger_nodes
