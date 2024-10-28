import frappe


@frappe.whitelist()
def get_list(session: str):
    query_data = {"session": session}
    contact_list_sql = """
        select c.name, c.user_id, c.user_name, body as last_message, m2.creation as last_message_time, 'contact' as type, message_type,
        (
            select count(*) from `tabCN PW Whatsapp Message` m
                where conversation_type = 'Personal'
                and m.user_id = c.user_id
                and m.status = 'Received'
                and m.session = m2.session
        ) as unread_count from `tabCN PW Contact` c
        left join  `tabCN PW Whatsapp Message` m2 on m2.user_id = c.user_id
        and session = %(session)s
        and m2.creation = (select max(m3.creation) from `tabCN PW Whatsapp Message` m3 where conversation_type = 'Personal'
                and m3.user_id = c.user_id
                and m3.session = m2.session)
        order by m2.creation desc;
    """
    contact_list = frappe.db.sql(contact_list_sql, values=query_data, as_dict=1)
    group_list_sql = """
        select g.name, g.group_id, g.group_name, body as last_message, m2.creation as last_message_time, 'group' as type,message_type,
        (
            select count(*) from `tabCN PW Whatsapp Message` m
                where conversation_type = 'Group'
                and m.group_id = g.group_id
                and m.status = 'Received'
                and m.session = m2.session
        ) as unread_count from `tabCN PW Whatsapp Group` g
        left join  `tabCN PW Whatsapp Message` m2 on m2.group_id = g.group_id
        and session = %(session)s
                and m2.creation = (select max(m3.creation) from `tabCN PW Whatsapp Message` m3 where conversation_type = 'Group'
                and m3.group_id = g.group_id
                and m3.session = m2.session)
        order by m2.creation desc
    """
    group_list = frappe.db.sql(group_list_sql, values=query_data, as_dict=1)
    complete_list = contact_list + group_list
    list_without_time = [c for c in complete_list if not c["last_message_time"]]
    list_with_time = [c for c in complete_list if c["last_message_time"]]
    list_with_time.sort(key=lambda x: x["last_message_time"] or 0, reverse=True)
    return list_with_time + list_without_time
