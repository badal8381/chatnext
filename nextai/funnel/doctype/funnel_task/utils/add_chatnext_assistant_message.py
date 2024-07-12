import uuid

import frappe

from nextai.funnel.doctype.funnel_task.funnel_task import set_funnel_user


def add_bot_message(
    session_id: str, message: str, user_id: str, status: str = "default"
):
    set_funnel_user()

    if not frappe.db.exists(
        "CNA Conversation", {"session": session_id, "user": user_id}
    ):
        raise frappe.ValidationError("Conversation not found")

    # create conversation
    conversation = frappe.get_doc(
        {
            "doctype": "CNA Conversation",
            "status": status,
            "user": user_id,
            "session": session_id,
            "id": str(uuid.uuid4()),
            "author": "Bot",
            "message_type": "Text",
            "message": message,
        }
    )

    conversation.insert(ignore_permissions=True)
    frappe.db.commit()
