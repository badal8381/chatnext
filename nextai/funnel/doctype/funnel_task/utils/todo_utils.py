import frappe
from frappe.core.doctype.communication.email import make as create_email
from frappe.utils import add_days, now_datetime


EMPLOYEE_FIELDNAME_GUESSES = ("employee", "employee_id", "emp", "emp_id")
def get_employee_name_from_doc(doctype: str, docname: str) -> str | None:
    if not (doctype and docname):
        return None
    meta = frappe.get_meta(doctype)
    employee_field = next(
        (
            df.fieldname
            for df in meta.fields
            if df.fieldname in EMPLOYEE_FIELDNAME_GUESSES
            or (df.fieldtype == "Link" and df.options in ("Employee", "Employee Master"))
        ),
        None,
    )
    if employee_field:
        employee_id = frappe.db.get_value(doctype, docname, employee_field)
        if employee_id:
            for emp_dt in ("Employee", "Employee Master"):
                user_vals = frappe.db.get_value(emp_dt, employee_id, "employee_name")
                if isinstance(user_vals, (tuple, list)):
                    user_vals = next((u for u in user_vals if u), None)
                if user_vals:
                    return user_vals
    return docname


def create_approval_todo(reference_type, reference_name, log):
    try:
        if not all([reference_type, reference_name, log]):
            raise ValueError(
                "Missing required parameters: reference_type, reference_name, or log"
            )
        reference_doc = frappe.get_doc(reference_type, reference_name)
        discription_name= get_employee_name_from_doc(reference_doc.doc_type, reference_doc.doc_name)
        approval_days = getattr(log, "approval_timeline_in_days", None)
        todo_category = getattr(log, "todo_category", "Approval Matrix")
        before_approval_email_template = getattr(log, "before_approval_email_template", None)
        allow_revoke = getattr(log, "allow_revoke", 0)
        allow_sendback = getattr(log, "allow_sendback", 0)
        custom_doctype_actions_with_form = getattr(log, "custom_doctype_actions_with_form", [])
        if allow_sendback:
            custom_doctype_actions = '["Approve", "Reject", "Send Back"]'
        else:
            custom_doctype_actions = '["Approve", "Reject"]'

        todo_fields = {
            "doctype": "ToDo",
            "status": "Open",
            "reference_type": reference_doc.doc_type,
            "reference_name": reference_doc.doc_name,
            "custom_doctype_actions": custom_doctype_actions,
            "custom_funnel_task": reference_doc.task,
            "custom_todo_type": todo_category,
            "custom_approval_type": "Approval Matrix",
            "assigned_by": frappe.session.user,
            "custom_doctype_actions_with_form": str(custom_doctype_actions_with_form),
            "custom_allow_revoke": allow_revoke,
            "description": f"Approval required for {reference_doc.doc_type} {discription_name}",
            "date": add_days(now_datetime(), approval_days) if approval_days else now_datetime(),
        }

        if log.user:
            todo_fields["allocated_to"] = log.user
            target_users = [log.user]
        elif log.role:
            todo_fields["role"] = log.role
            user_roles = frappe.get_all(
                "Has Role",
                filters={"role": log.role, "parenttype": "user"},
                fields=["parent"],
            )
            target_users = [ur.parent for ur in user_roles]
        else:
            raise ValueError("Approval log missing both user and role")

        user_id = frappe.session.user
        frappe.session.user = "Administrator"
        for _target_user in target_users:
            already_shared = frappe.db.exists(
                "DocShare",
                {
                    "user": _target_user,
                    "share_doctype": reference_doc.doc_type,
                    "share_name": reference_doc.doc_name,
                },
            )
            if not already_shared:
                share_doc = frappe.new_doc("DocShare")
                share_doc.user = _target_user
                share_doc.share_doctype = reference_doc.doc_type
                share_doc.share_name = reference_doc.doc_name
                share_doc.read = 1
                share_doc.save(ignore_permissions=True)
        frappe.session.user = user_id

        frappe.enqueue(
            "frappe.desk.doctype.notification_log.notification_log.make_notification_logs",
            enqueue_after_commit=True,
            users=target_users,
            now=False,
            doc={
                "type": "Share",
                "document_type": reference_doc.doc_type,
                "subject": "Approval Required for "
                           + reference_doc.doc_type
                           + " "
                           + discription_name,
                "document_name": reference_doc.doc_name,
                "from_user": frappe.session.user,
            },
        )

        todo = frappe.get_doc(todo_fields)
        todo.insert(ignore_permissions=True)
        log.db_set("todo_reference", todo.name)

        if before_approval_email_template:
            rows = frappe.get_all(
                "User",
                filters={"name": ["in", target_users], "enabled": 1},
                fields=["name", "email"],
            )
            recipients = []
            for r in rows:
                cand = (r.get("email") or r.get("name") or "").strip()
                if cand and "@" in cand:
                    recipients.append(cand.lower())
            recipients = sorted(set(recipients))
            if recipients:
                template_doc = frappe.get_cached_doc("Email Template", before_approval_email_template)
                doc = frappe.get_doc(reference_doc.doc_type, reference_doc.doc_name)
                context = frappe._dict(
                    doc=doc,
                    log=log,
                    todo_name=todo.name,
                    doctype=reference_doc.doc_type,
                    name=reference_doc.doc_name,
                    recipients=recipients,
                )
                subject = frappe.render_template(template_doc.subject or "", context)
                content = frappe.render_template(template_doc.response or "", context)
                cur_user = frappe.session.user
                frappe.session.user = "Administrator"
                try:
                    create_email(
                        recipients=", ".join(recipients),
                        subject=subject,
                        content=content,
                        doctype=reference_doc.doc_type,
                        name=reference_doc.doc_name,
                        communication_medium="Email",
                        send_email=True,
                    )
                finally:
                    frappe.session.user = cur_user

        return todo.name

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "create_approval_todo")
        raise Exception(f"[ToDo Creation Failed] {str(e)}")
