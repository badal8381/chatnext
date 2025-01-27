import frappe

from nextai.personal_whatsapp_integration.doctype.cn_pw_whatsapp_session.cn_pw_whatsapp_session import (
    check_is_system_manager,
)
from nextai.personal_whatsapp_integration.doctype.utils import waha_api_dispatcher


@frappe.whitelist()
def get_list(session: str, limit: str):
    limit = int(limit)
    user = frappe.session.user
    is_system_manager = check_is_system_manager(user)
    query_data = {"session": session, "user": user, "limit": limit}
    session_doc = frappe.get_doc("CN PW Whatsapp Session", session)
    full_access = any(
        child.user_assign == user and child.all_access == True
        for child in session_doc.session_assign_to
    )

    if is_system_manager or user == "Administrator" or full_access:
        contact_list_sql = """
            select 
                c.name, 
                c.user_id, 
                c.user_name,
                c.custom_mark_as_read, 
                c.profile_picture, 
                body as last_message, 
                m2.creation as last_message_time, 
                'contact' as type, 
                message_type,
                (
                    select count(*) 
                    from `tabCN PW Whatsapp Message` m
                    where conversation_type = 'Personal'
                    and m.user_id = c.user_id
                    and m.status = 'Received'
                    and m.session = m2.session
                ) as unread_count,
                exists (
                    select 1
                    from `tabCN PW Archived` ac 
                    where ac.session_name = %(session)s
                    and ac.parent = c.user_id
                ) as is_archived
            from 
                `tabCN PW Contact` c
            left join  
                `tabCN PW Whatsapp Message` m2 
                on m2.user_id = c.user_id
                and m2.session = %(session)s
                and m2.creation = (
                    select max(m3.creation) 
                    from `tabCN PW Whatsapp Message` m3 
                    where conversation_type = 'Personal'
                    and m3.user_id = c.user_id
                    and m3.session = m2.session
                )
            order by 
                m2.creation desc
                limit %(limit)s;
        """
        group_list_sql = """
                select g.name, g.group_id, g.group_name,g.custom_mark_as_read,g.profile_picture, body as last_message, m2.creation as last_message_time, 'group' as type,message_type,
                (
                    select count(*) from `tabCN PW Whatsapp Message` m
                        where conversation_type = 'Group'
                        and m.group_id = g.group_id
                        and m.status = 'Received'
                        and m.session = m2.session
                ) as unread_count,
                 exists (
                select 1
                from `tabCN PW Archived` ac 
                where ac.session_name = %(session)s
                and ac.parent = g.group_id
            ) as is_archived
            from `tabCN PW Whatsapp Group` g
                left join  `tabCN PW Whatsapp Message` m2 on m2.group_id = g.group_id
                and session = %(session)s
                        and m2.creation = (select max(m3.creation) from `tabCN PW Whatsapp Message` m3 where conversation_type = 'Group'
                        and m3.group_id = g.group_id
                        and m3.session = m2.session)
                order by m2.creation desc
                limit %(limit)s;
            """
    else:
        contact_list_sql = """
                   select 
                       c.name, 
                       c.user_id, 
                       c.user_name, 
                       c.profile_picture,
                       c.custom_mark_as_read, 
                       body as last_message, 
                       m2.creation as last_message_time, 
                       'contact' as type, 
                       message_type,
                       (
                           select count(*) 
                           from `tabCN PW Whatsapp Message` m
                           where conversation_type = 'Personal'
                           and m.user_id = c.user_id
                           and m.status = 'Received'
                           and m.session = m2.session
                       ) as unread_count,
                       exists (
                           select 1
                           from `tabCN PW Archived` ac 
                           where ac.session_name = %(session)s
                           and ac.parent = c.user_id
                       ) as is_archived
                   from 
                       `tabCN PW Contact` c
                   left join  
                       `tabCN PW Whatsapp Message` m2 
                       on m2.user_id = c.user_id
                       and m2.session = %(session)s
                       and m2.creation = (
                           select max(m3.creation) 
                           from `tabCN PW Whatsapp Message` m3 
                           where conversation_type = 'Personal'
                           and m3.user_id = c.user_id
                           and m3.session = m2.session
                       )
                   left join 
                       `tabCN PW Contact Access` ca 
                       on ca.parent = c.name
                       and ca.user_assign = %(user)s
                   where 
                       ca.user_assign = %(user)s
                   order by 
                       m2.creation desc
                       limit %(limit)s;
               """
        group_list_sql = """
               select 
                    g.name, 
                    g.group_id, 
                    g.group_name, 
                    g.profile_picture,
                    g.custom_mark_as_read,
                    m2.body as last_message, 
                    m2.creation as last_message_time, 
                    'group' as type, 
                    m2.message_type,
                    (
                    select count(*) 
                        from `tabCN PW Whatsapp Message` m
                        where 
                        m.conversation_type = 'Group'
                        and m.group_id = g.group_id
                        and m.status = 'Received'
                        and m.session = m2.session
                        ) as unread_count,
                    exists (
                    select 1
                    from `tabCN PW Archived` ac
                    where 
                    ac.session_name = %(session)s
                    and ac.parent = g.group_id
                    ) as is_archived
                    from 
                    `tabCN PW Whatsapp Group` g
                    left join 
                    `tabCN PW Whatsapp Message` m2 
                    on m2.group_id = g.group_id
                    and m2.session = %(session)s
                    and m2.creation = (
                    select max(m3.creation) 
                    from `tabCN PW Whatsapp Message` m3
                    where 
                    m3.conversation_type = 'Group'
                    and m3.group_id = g.group_id
                    and m3.session = m2.session
                    )
                    left join 
                    `tabCN PW Contact Access` ca 
                    on ca.parent = g.group_id
                    and ca.user_assign = %(user)s
                    where 
                    ca.user_assign = %(user)s 
                    order by 
                    m2.creation desc
                    limit %(limit)s;
            """
    contact_list = frappe.db.sql(contact_list_sql, values=query_data, as_dict=True)
    group_list = frappe.db.sql(group_list_sql, values=query_data, as_dict=1)
    complete_list = contact_list + group_list
    list_without_time = [c for c in complete_list if not c["last_message_time"]]
    list_with_time = [c for c in complete_list if c["last_message_time"]]
    list_with_time.sort(key=lambda x: x["last_message_time"] or 0, reverse=True)
    return list_with_time + list_without_time


def is_group_contact_access_available(chat_id: str, session: str):
    conversation_type = "Group" if chat_id.endswith("@g.us") else "Personal"
    doctype = (
        "CN PW Whatsapp Group" if conversation_type == "Group" else "CN PW Contact"
    )
    user = frappe.session.user
    is_system_manager = check_is_system_manager(user)
    try:
        contact_doc = frappe.get_doc(doctype, chat_id)
    except frappe.DoesNotExistError:
        return f"{doctype} with ID {chat_id} does not exist"

    chat_assign_field = (
        "group_assign_to" if conversation_type == "Group" else "contact_assign_to"
    )
    chat_access = any(
        child.user_assign == user for child in getattr(contact_doc, chat_assign_field)
    )
    try:
        session_doc = frappe.get_doc("CN PW Whatsapp Session", session)
    except frappe.DoesNotExistError:
        return f"Session {session} does not exist"

    session_has_access = any(
        child.user_assign == user for child in session_doc.session_assign_to
    )
    full_access = any(
        child.user_assign == user and child.all_access == True
        for child in session_doc.session_assign_to
    )
    if (
        is_system_manager
        or user == "Administrator"
        or (chat_access and session_has_access)
        or full_access
    ):
        return True
    return False


@frappe.whitelist()
def archive_user(chat_id: str, session: str):
    if not is_group_contact_access_available(chat_id, session):
        raise frappe.PermissionError("You are not allowed to archive this user")
    if chat_id.endswith("@c.us"):
        doctype_name = "CN PW Contact"
    elif chat_id.endswith("@g.us"):
        doctype_name = "CN PW Whatsapp Group"
    else:
        return "chat id is not valid"
    if doctype_name:
        chat_doc = frappe.get_doc(doctype_name, chat_id)
        session_exists = any(
            child.session_name == session for child in chat_doc.archived_by
        )

        if session_exists:
            return "Session already exists in archived list"
        else:
            url = f"/api/{session}/chats/{chat_id}/archive"
            return waha_api_dispatcher("POST", url)


@frappe.whitelist()
def unarchive_user(chat_id: str, session: str):
    if not is_group_contact_access_available(chat_id, session):
        raise frappe.PermissionError("You are not allowed to un archive this user")
    if chat_id.endswith("@c.us"):
        doctype_name = "CN PW Contact"
    elif chat_id.endswith("@g.us"):
        doctype_name = "CN PW Whatsapp Group"
    else:
        return "chat id is not valid"
    if doctype_name:
        chat_doc = frappe.get_doc(doctype_name, chat_id)
        session_exists = any(
            child.session_name == session for child in chat_doc.archived_by
        )
        if session_exists:
            url = f"/api/{session}/chats/{chat_id}/unarchive"
            response = waha_api_dispatcher("POST", url)
            return response
        else:
            return "Session does not exists in archived list"


@frappe.whitelist()
def assign_user_to_contact(user: str, chat_id: str):
    doctype_name = (
        "CN PW Whatsapp Group" if chat_id.endswith("@g.us") else "CN PW Contact"
    )
    contact_doc = frappe.get_doc(doctype_name, chat_id)
    chat_assign_field = (
        "group_assign_to" if chat_id.endswith("@g.us") else "contact_assign_to"
    )
    user_data = frappe.db.get_value("User", user, ["full_name"], as_dict=True)
    user_exists = False
    for row in getattr(contact_doc, chat_assign_field):
        if row.user_assign == user:
            user_exists = True
            break
    if not user_exists:
        try:
            contact_doc.append(
                chat_assign_field,
                {"user_assign": user, "full_name": user_data["full_name"]},
            )
            contact_doc.save()
            frappe.db.commit()
        except Exception as e:
            return f"error assigning user to contact  {str(e)}"
        return f"User {user} has been assigned to {chat_id}"
    else:
        return f"User {user} has been already assigned to the contact {chat_id}"


@frappe.whitelist()
def un_assign_user_to_contact(user: str, chat_id: str):
    doctype_name = (
        "CN PW Whatsapp Group" if chat_id.endswith("@g.us") else "CN PW Contact"
    )
    contact_doc = frappe.get_doc(doctype_name, chat_id)
    chat_assign_field = (
        "group_assign_to" if chat_id.endswith("@g.us") else "contact_assign_to"
    )
    user_exists = False
    for row in getattr(contact_doc, chat_assign_field):
        if row.user_assign == user:
            user_exists = True
            break
    if not user_exists:
        return f"User Doesn't exist in contact: {chat_id}"
    else:
        try:
            removed = False
            for row in getattr(contact_doc, chat_assign_field):
                if row.user_assign == user:
                    contact_doc.remove(row)
                    removed = True
                    break
            if removed:
                contact_doc.save()
                frappe.db.commit()
                return f"User {user} has been removed from the chat Id : {chat_id}"
        except Exception as e:
            return f"error assigning user to contact  {str(e)}"


@frappe.whitelist()
def get_detail(chat_id: str, session: str):
    doctype_name = (
        "CN PW Whatsapp Group" if chat_id.endswith("@g.us") else "CN PW Contact"
    )
    user = frappe.session.user
    is_system_manager = check_is_system_manager(user)
    session_doc = frappe.get_doc("CN PW Whatsapp Session", session)
    full_access = any(
        child.user_assign == user and child.all_access == True
        for child in session_doc.session_assign_to
    )
    try:
        contact_doc = frappe.get_doc(doctype_name, chat_id)
    except frappe.DoesNotExistError:
        return f"The document with ID '{chat_id}' does not exist in {doctype_name}."
    except Exception as e:
        frappe.log_error(message=str(e), title="Error in get_detail")
        return "An unexpected error occurred while fetching the contact details."

    chat_assign_field = (
        "group_assign_to" if chat_id.endswith("@g.us") else "contact_assign_to"
    )

    if not hasattr(contact_doc, chat_assign_field):
        return f"The field '{chat_assign_field}' does not exist in the document."

    chat_access = any(
        child.user_assign == user
        for child in getattr(contact_doc, chat_assign_field, [])
    )
    session_has_access = any(
        child.user_assign == user for child in session_doc.session_assign_to
    )
    if (
        is_system_manager
        or user == "Administrator"
        or (chat_access and session_has_access)
        or full_access
    ):
        return contact_doc
    else:
        return f"You don't have access {user} to this contact."


@frappe.whitelist()
def Mark_as_read_conditional(chat_id: str, mark_as_read: bool):
    doctype_name = (
        "CN PW Whatsapp Group" if chat_id.endswith("@g.us") else "CN PW Contact"
    )
    chat_doc = frappe.get_doc(doctype_name, chat_id)
    chat_doc.custom_mark_as_read = mark_as_read
    chat_doc.save()
    frappe.db.commit()

    return chat_doc
