import frappe

from nextai.funnel.doctype.funnel_task.utils.can_execute_funnel import can_execute


def get_executable_trigger_nodes(nodes):
    user_id = frappe.session.user
    if user_id == "Administrator":
        return nodes

    executable_trigger_nodes = []
    for node in nodes:
        # TODO: optimize this
        if can_execute(node.funnel_name):
            executable_trigger_nodes.append(node)

    return executable_trigger_nodes
