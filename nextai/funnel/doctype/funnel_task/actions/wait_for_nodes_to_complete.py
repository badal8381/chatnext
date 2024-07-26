import frappe

from nextai.funnel.doctype.funnel_task import action_return_keys


def get_parent_nodes(node_id: str):
    values = {"node_id": node_id}
    nodes = frappe.db.sql(
        """
        select * 
        from `tabFunnel Definition`
        where element_type = 'Action'
        and id in (
            select target
            from `tabFunnel Definition`
            WHERE `element_type` = 'edge'
            and parenttype = 'Funnel Published' 
            and targethandle = 'input'
            and target in (
                SELECT id
                FROM `tabFunnel Definition`
                WHERE parenttype = 'Funnel Published' 
                and  id = %(node_id)s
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
    current_parent_node_id = "__find_parent_node_id__"
    variables[variable_name] = executed_nodes

    parent_nodes = get_parent_nodes(node_id)
    parent_node_ids = [pn.id for pn in parent_nodes]

    is_all_executed = True
    for parent_node_id in parent_node_ids:
        is_all_executed = is_all_executed and parent_node_id in executed_nodes

    return {
        action_return_keys.skip_task_creation: is_all_executed,
    }
