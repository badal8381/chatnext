import frappe

from nextai.funnel.doctype.funnel_task import action_return_keys, task_states
from nextai.funnel.doctype.funnel_task.utils.create_update_task import (
    update_task_status,
)


def get_parent_nodes(action_node_id):
    values = {"id": action_node_id}
    nodes = frappe.db.sql(
        """
        select * from `tabFunnel Definition`
        where id in (
            select source
            from `tabFunnel Definition`
            WHERE `element_type` = 'edge'
            and parenttype = 'Funnel Published' 
            and target in (
                SELECT id
                FROM `tabFunnel Definition`
                WHERE parenttype = 'Funnel Published' 
                and  id = %(id)s
            )
        );
        """,
        values=values,
        as_dict=1,
    )
    return nodes


def wait_for_nodes_to_complete(action_node, variables):
    node_id = action_node.id
    variable_name = f"node_wait_for_at-{node_id}"
    executed_nodes = variables.get(variable_name, [])

    current_task_doc = frappe.get_doc("Funnel Task", variables["task_name"])
    current_parent_node_id = current_task_doc.trigger_node_id

    executed_nodes.append(current_parent_node_id)
    variables[variable_name] = executed_nodes

    parent_nodes = get_parent_nodes(node_id)
    parent_node_ids = [pn.id for pn in parent_nodes]

    is_all_executed = True
    for parent_node_id in parent_node_ids:
        is_all_executed = is_all_executed and parent_node_id in executed_nodes

    need_to_wait_for_oter_nodes = not is_all_executed

    if need_to_wait_for_oter_nodes:
        update_task_status(
            variables["task_name"],
            task_states.CANCELLED,
            {
                "cancel_reason": "all parent nodes not executed",
                "exec_details": {
                    "parent_node_ids": parent_node_ids,
                    "current_parent_node_id": current_parent_node_id,
                    "current_node_id": node_id,
                    "executed_parent_nodes": executed_nodes,
                },
            },
        )

    return {
        action_return_keys.skip_task_creation: need_to_wait_for_oter_nodes,
        action_return_keys.skip_task_update: need_to_wait_for_oter_nodes,
        action_return_keys.result: {
            "parent_node_ids": parent_node_ids,
            "executed_parent_nodes": executed_nodes,
            "info": "all parent nodes are executed",
        },
    }
