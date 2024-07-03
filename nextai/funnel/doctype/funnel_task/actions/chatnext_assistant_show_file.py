import json
import uuid

import frappe

from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)


def chatnext_assistant_show_file(action_node, variables):
    action_data = json.loads(action_node.data)

    session = variables.get("session_id")
    user_id = variables.get("user_id")

    file_path = action_data.get("file_path")
    open_file_doc = action_data.get("open_file_doc")
    enable_download = action_data.get("enable_download")
    file_path = format_with_variables(file_path, variables)

    filename = None
    file_docname = None
    if frappe.db.exists("File", file_path):
        file_doc = frappe.get_doc("File", file_path)
        file_path = file_doc.file_url
        filename = file_doc.file_name
        file_docname = file_doc.name
    elif open_file_doc:
        file_doc = frappe.get_doc("File", {"file_url": file_path})
        file_path = file_doc.file_url
        filename = file_doc.file_name
        file_docname = file_doc.name

    conversation = frappe.get_doc(
        {
            "doctype": "CNA Conversation",
            "status": "default",
            "user": user_id,
            "session": session,
            "id": str(uuid.uuid4()),
            "author": "Bot",
            "message_type": "Preview",
            "message": json.dumps(
                {
                    "type": "file",
                    "file_url": file_path,
                    "filename": filename,
                    "file_docname": file_docname,
                    "open_file_doc": open_file_doc,
                    "enable_download": enable_download,
                },
                indent=2,
                default=str,
            ),
        }
    )
    conversation.insert()
    return {}
