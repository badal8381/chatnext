import frappe

ON_ERROR_HANDLE_NAME = "$__on__error__$"


def get_next_action_nodes(action_node_id):
    values = {"id": action_node_id, "error_handle_id": ON_ERROR_HANDLE_NAME}
    # TODO: update for multiple action targeting one action
    nodes = frappe.db.sql(
        """
        select * from `tabFunnel Definition`
        where element_type = 'Action'
        and id in (
            select target
            from `tabFunnel Definition`
            WHERE `element_type` = 'edge'
            and parenttype = 'Funnel Published' 
            and sourcehandle = 'output'
            and sourcehandle != %(error_handle_id)s
            and source in (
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


def get_next_action_nodes_with_source_handle_id(action_node_id, handle_id):
    values = {"id": action_node_id, "handle_id": handle_id}
    nodes = frappe.db.sql(
        """
        select * from `tabFunnel Definition` 
        where element_type = 'Action' 
        and parenttype = 'Funnel Published' 
        and id in (
            select target
            from `tabFunnel Definition`
            WHERE `element_type` = 'edge' 
            and sourcehandle = %(handle_id)s
            and parenttype = 'Funnel Published' 
            and source in (
                SELECT id
                FROM `tabFunnel Definition`
                WHERE `element_type` = 'Action'
                and parenttype = 'Funnel Published'
                and  id = %(id)s
            )
        );
        """,
        values=values,
        as_dict=1,
    )
    return nodes


def get_action_nodes_from_trigger(trigger_id):
    values = {
        "trigger_id": trigger_id,
    }
    # TODO: update for multiple triggers targeting one action
    nodes = frappe.db.sql(
        """
        select * from `tabFunnel Definition`
        where element_type = 'Action'
        and parenttype = 'Funnel Published'
        and id in (
            select target
            from `tabFunnel Definition`
            WHERE `element_type` = 'edge'
            and sourcehandle = 'output'
            and source = %(trigger_id)s
            and parenttype = 'Funnel Published'
        );
    """,
        values=values,
        as_dict=1,
    )
    return nodes


def get_action_nodes_from_trigger_with_source_handle_id(trigger_id, handle_id):
    values = {
        "trigger_id": trigger_id,
        "handle_id": handle_id
    }
    # TODO: update for multiple triggers targeting one action
    nodes = frappe.db.sql(
        """
        select * from `tabFunnel Definition`
        where element_type = 'Action'
        and parenttype = 'Funnel Published'
        and id in (
            select target
            from `tabFunnel Definition`
            WHERE `element_type` = 'edge'
            and sourcehandle = %(handle_id)s
            and parenttype = 'Funnel Published'
            and source = %(trigger_id)s
        );
    """,
        values=values,
        as_dict=1,
    )
    return nodes


def get_node_from_id(node_id):
    values = {"id": node_id}
    node = frappe.db.sql(
        """
        SELECT *
        FROM `tabFunnel Definition`
        WHERE parenttype = 'Funnel Published' 
        and id = %(id)s
    """,
        values=values,
        as_dict=1,
    )
    return node


def get_action_node_from_id(node_id):
    values = {"id": node_id}
    node = frappe.db.sql(
        """
        SELECT *
        FROM `tabFunnel Definition`
        WHERE element_type = 'Action'
        and parenttype = 'Funnel Published' 
        and id = %(id)s
    """,
        values=values,
        as_dict=1,
    )
    return node
