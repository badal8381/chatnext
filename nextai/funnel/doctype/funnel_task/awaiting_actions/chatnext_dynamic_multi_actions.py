import json
import uuid
import frappe
from frappe.utils import now
from nextai.funnel.doctype.funnel_task.actions.fetch_approval_matrix import get_user_from_doc
from nextai.funnel.doctype.funnel_task.utils.create_update_task import (
    update_task_status,
)
from nextai.funnel.doctype.funnel_task import task_states
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import (
    get_next_action_nodes,
)
from nextai.funnel.doctype.funnel_task.utils.create_update_task import create_new_task
from nextai.funnel.doctype.funnel_task.funnel_task import (
    queue_execute_pending_tasks,
    set_funnel_user,
)
from nextai.funnel.doctype.funnel_task.utils.submit_form_data import log_form_submission
from nextai.funnel.doctype.funnel_task.utils.todo_utils import create_approval_todo
from nextai.funnel.doctype.funnel_task.actions.chatnext_dynamic_multi_actions import (
    fetch_employee_from_doc,
    fetch_employee_from_linked_doc,
    fetch_reporting_manager_user,
    get_employee_or_user_field,
)
from frappe.core.doctype.communication.email import make as create_email

# This function handles the selection of an action from a ToDo item
def action_select_handler(todo_doc, selected_action, user_id, variables=None):
    if variables is None:
        variables = {}
    frappe.logger("nextai").error(f"action_select_handler: {selected_action} for ToDo {todo_doc.name}")
    action_map = {
        "approve":  {"todo_status": "Closed",    "outcome": "Approved"},
        "reject":   {"todo_status": "Cancelled", "outcome": "Rejected"},
        "sendback": {"todo_status": "Closed",    "outcome": "Send Back"},
    }
    norm = (selected_action or "").strip().lower().replace(" ", "")
    frappe.logger("action").error(f"Normalized action: {norm}")
    if norm not in action_map:  # <-- add this guard
        raise ValueError(f"Invalid action selected: {selected_action}")

    status = action_map[norm]["todo_status"]
    todo = frappe.get_doc("ToDo", todo_doc.name)
    return process_approval_action(todo, user_id, status, outcome=action_map[norm]["outcome"])


# This function processes the approval action based on the ToDo item and selected status
def process_approval_action(todo, user_id, status, outcome=None):
    if status not in ["Closed", "Cancelled"]:
        return

    log_name = frappe.db.get_value(
        "Approval Log Entry", {"todo_reference": todo.name}, "name"
    )
    if not log_name:
        raise ValueError(f"Approval Log Entry not found for ToDo {todo.name}")

    approval_log = frappe.get_doc("Approval Log Entry", log_name)

    # Decide which form (if any) to show before committing the outcome
    form_link = None
    if outcome == "Approved":
        form_link = getattr(approval_log, "form_for_approval", None)
    elif outcome == "Rejected":
        form_link = getattr(approval_log, "form_for_rejection", None)
    elif outcome == "Send Back":
        form_link = None 
    if form_link:
        form_data = frappe.get_value("Microapp Form Widget", form_link, "custom_form_data")
        new_session_id = trigger_form_conversation(
            form_data,
            user_id,
            on_submit={
                "method": "nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_dynamic_multi_actions.on_doc_action_form_submitted",
                "payload": {
                    "doc_action_name": todo.name,
                    "selected_option": outcome,     # pass semantic result now
                    "todo_status": status,     # keep ToDo status for later
                    "approval_log_name": approval_log.name,
                    "user_id": user_id,
                },
            },
        )
        return {"session": new_session_id}
    else:
        return process_after_form_submission(
            approval_log=approval_log,
            status=outcome,
            user_id=user_id,
            doc_action_name=todo.name,
            todo_status=status,
        )

   
# --- on_doc_action_form_submitted: selected_option now equals the outcome; use todo_status too

def on_doc_action_form_submitted(
    submission,
    doc_action_name,
    selected_option,   # "Approved" | "Rejected" | "Send Back"
    approval_log_name,
    user_id,
    session_id=None,
    todo_status=None,  # new
):
    approval_log = frappe.get_doc("Approval Log Entry", approval_log_name)

    if isinstance(submission, str):
        try:
            submission_data = json.loads(submission)
        except Exception:
            submission_data = {}
    elif isinstance(submission, dict):
        submission_data = submission
    else:
        submission_data = {}

    if selected_option == "Approved":
        approval_log.approval_response_data = submission_data
    elif selected_option == "Rejected":
        approval_log.rejection_response_data = submission_data

    approval_log.save(ignore_permissions=True)
    log_form_submission(
        reference_doctype=approval_log.parenttype,
        reference_docname=approval_log.parent,
        reference_form=(
            approval_log.form_for_approval if selected_option == "Approved"
            else (getattr(approval_log, "form_for_sendback", None) or approval_log.form_for_rejection)
        ),
        submitted_by=user_id,
        form_data=submission_data,
    )

    close_assistant_action(doc_action_name, selected_option, user_id, session_id)

    # selected_option is the outcome now
    process_after_form_submission(
        approval_log=approval_log,
        status=selected_option,
        user_id=user_id,
        new_session_id=session_id,
        doc_action_name=doc_action_name,
        todo_status=todo_status or ("Closed" if selected_option in ("Approved", "Send Back") else "Cancelled"),
    )

# This function sends a UI action to close the modal after approval/rejection
def close_assistant_action(doc_action_name, selected_option, user_id, session_id=None):
    """Sends UI action to close the modal after approval/rejection."""
    conversation = frappe.get_doc(
        {
            "doctype": "CNA Conversation",
            "status": "pending",
            "user": user_id,
            "session": session_id,
            "id": str(uuid.uuid4()),
            "author": "Bot",
            "message_type": "UI Action",
            "message": json.dumps(
                {"action_type": "close_modal"}, indent=2, default=str
            ),
        }
    )
    conversation.insert(ignore_permissions=True)

# This function processes the form submission after an approval/rejection action
def process_after_form_submission(approval_log, status, user_id, new_session_id=None, doc_action_name=None, todo_status=None):
    """Handles the document updates, tracker updates, and email notifications after approval/rejection."""
    approval_log.status = status
    approval_log.approval_time = now()

    # 🔽 Update target document if configured
    try:
        target_doc = frappe.get_doc(approval_log.parenttype, approval_log.parent)
        doc = frappe.get_doc(target_doc.doc_type, target_doc.doc_name)

        if status == "Approved":
            if approval_log.update_field and approval_log.update_value:
                doc.set(approval_log.update_field, approval_log.update_value)
        elif status == "Rejected":
            if approval_log.field_to_update_on_rejection and approval_log.new_value_on_rejection:
                doc.set(approval_log.field_to_update_on_rejection, approval_log.new_value_on_rejection)

        doc.save(ignore_permissions=True)
        if doc_action_name:
            todo = frappe.get_doc("ToDo", doc_action_name)
            todo.status = todo_status
            todo.custom_selected_doctype_action= status
            todo.save(ignore_permissions=True)

    except Exception as e:
        frappe.log_error(
            frappe.get_traceback(), "Failed to update document field from approval log"
        )
        frappe.throw(f"Failed to update target document: {str(e)}")

    approval_log.save()
    approval_log.reload()

    tracker = frappe.get_doc("Approval Tracker", approval_log.parent)

    # 📩 Post-action email
    target_type = (
        approval_log.approval_email_recipient
        if approval_log.status == "Approved"
        else approval_log.rejection_email_recipient
    )
    recipients = get_post_action_recipients(tracker, approval_log, target_type)
    if recipients:
        send_custom_post_action_email(
            tracker, approval_log, recipients, approval_log.status.lower()
        )

     # Terminal outcomes
    if status == "Rejected":
        tracker.status = "Rejected"
        tracker.save()
        return

    if status == "Send Back":
        tracker.status = "Send Back"
        tracker.save()
        return
    # Sequential approval
    if tracker.approval_mode == "Sequential":
        tracker.current_approval_step += 1
        if tracker.current_approval_step < len(tracker.approval_stages):
            tracker.save()
            process_next_approval_stage(tracker)
        else:
            tracker.status = "Approved"
            tracker.save()
            task = update_task_status(tracker.task, task_states.COMPLETED)
            next_action_nodes = get_next_action_nodes(task.target_node_id)
            for next_node in next_action_nodes:
                create_new_task(task.workflow, next_node.id, tracker.task, task.name)
            queue_execute_pending_tasks()

    # Parallel approval
    elif tracker.approval_mode == "Parallel":
        if all(log.status == "Approved" for log in tracker.approval_logs):
            tracker.status = "Approved"
            tracker.save()
            task = update_task_status(tracker.task, task_states.COMPLETED)
            next_action_nodes = get_next_action_nodes(task.target_node_id)
            for next_node in next_action_nodes:
                create_new_task(task.workflow, next_node.id, tracker.task, task.name)
            queue_execute_pending_tasks()

# This function handles the API action for bulk processing of ToDo items
@frappe.whitelist()
def action_api_handler(todo_ids, selected_action, variables=None):
    user_id = frappe.session.user
    set_funnel_user()
    for todo_id in todo_ids:
        if todo_id:
            todo = frappe.get_doc("ToDo", todo_id)
            action_select_handler(todo, selected_action, user_id, variables)

    return {"status": "success", "message": "Bulk action processed successfully."}

# This function processes the next approval stage in the approval tracker
def process_next_approval_stage(tracker):
    while tracker.current_approval_step < len(tracker.approval_stages):
        next_stage = tracker.approval_stages[tracker.current_approval_step]
        metrix_doc = frappe.get_doc("Approval Policy Matrix", tracker.approval_matrix)
        approver_type = next_stage.get("approver_type")
        update_field = next_stage.get("update_field")
        update_value = next_stage.get("update_value")
        email_template = next_stage.get("email_template")
        approval_email_recipient = next_stage.get("approval_email_recipient")
        field_to_update_on_rejection = next_stage.get("field_to_update_on_rejection")
        new_value_on_rejection = next_stage.get("new_value_on_rejection")
        rejection_email_template = next_stage.get("rejection_email_template")
        rejection_email_recipient = next_stage.get("rejection_email_recipient")
        form_for_approval = next_stage.get("form_for_approval")
        form_for_rejection = next_stage.get("form_for_rejection")
        approval_timeline_in_days = next_stage.get("approval_timeline_in_days")
        before_approval_email_template = next_stage.get("before_approval_email_template")
        cc_applicable = next_stage.get("cc_applicable")
        cc_based_on= next_stage.get("cc_based_on")
        cc_role= next_stage.get("cc_role")
        cc_employee_field= next_stage.get("cc_employee_field")
        allow_revoke=next_stage.get("allow_revoke")
        allow_sendback=next_stage.get("allow_sendback")
        todo_category=metrix_doc.todo_category
        custom_doctype_actions_with_form = []
        if form_for_approval:
            custom_doctype_actions_with_form.append("Approve")
        if form_for_rejection:
            custom_doctype_actions_with_form.append("Reject")

        def create_pending_log(**kwargs):
            log = tracker.append(
                "approval_logs",
                {
                    "status": "Pending",
                    "approver_type": approver_type,
                    "update_field": update_field,
                    "update_value": update_value,
                    "email_template": email_template,
                    "approval_email_recipient": approval_email_recipient,
                    "field_to_update_on_rejection": field_to_update_on_rejection,
                    "new_value_on_rejection": new_value_on_rejection,
                    "rejection_email_template": rejection_email_template,
                    "rejection_email_recipient": rejection_email_recipient,
                    "form_for_approval": form_for_approval,
                    "form_for_rejection": form_for_rejection,
                    "cc_applicable": cc_applicable,
                    "cc_based_on": cc_based_on,
                    "cc_role": cc_role,
                    "cc_employee_field": cc_employee_field,
                    "allow_revoke": allow_revoke,
                    "allow_sendback": allow_sendback,
                    "todo_category": todo_category,
                    "approval_timeline_in_days": approval_timeline_in_days,
                    "before_approval_email_template": before_approval_email_template,
                    "custom_doctype_actions_with_form": custom_doctype_actions_with_form,
                    **kwargs,
                },
            )
            log.insert(ignore_permissions=True)
            create_approval_todo(tracker.doctype, tracker.name, log)
            return log

        if approver_type == "Level":
            employee = (
                fetch_employee_from_doc(
                    tracker.doc_type, tracker.doc_name, metrix_doc.select_employee_field
                )
                if metrix_doc.parent_employee_link_field == "doc"
                else fetch_employee_from_linked_doc(
                    tracker.doc_type,
                    tracker.doc_name,
                    metrix_doc.select_employee_field,
                    metrix_doc.parent_employee_link_field,
                )
            )
            if employee:
                user = fetch_reporting_manager_user(employee, next_stage.get("level"))
                if user:
                    create_pending_log(user=user, role=next_stage.get("role"))
                    return
        elif approver_type == "Role":
            create_pending_log(role=next_stage.get("role"))
            return
        elif approver_type == "User":
            user = next_stage.get("user")
            if user:
                create_pending_log(user=user)
                return
        elif approver_type == "Field":
            field_name = next_stage.get("user_field")
            field_doc = frappe.get_doc(tracker.doc_type, tracker.doc_name)
            user = field_doc.get(field_name)
            if user:
                create_pending_log(user=user)
                return
        elif approver_type == "Employee Doc Field":
            u = next_stage.get("employee_doc_field")
            user=get_employee_or_user_field(tracker.doc_type,tracker.doc_name,u)
            if user and frappe.db.exists("User", user):
                create_pending_log(user=user)
                return
        # Handle skipped stage
        if tracker.allow_skip_missing_level:
            tracker.append(
                "approval_logs",
                {
                    "status": "Skipped",
                    "role": None,
                    "user": None,
                    "approver_type": approver_type,
                    "update_field": update_field,
                    "update_value": update_value,
                    "email_template": email_template,
                    "approval_email_recipient": approval_email_recipient,
                    "field_to_update_on_rejection": field_to_update_on_rejection,
                    "new_value_on_rejection": new_value_on_rejection,
                    "rejection_email_template": rejection_email_template,
                    "rejection_email_recipient": rejection_email_recipient,
                    "cc_applicable": cc_applicable,
                    "cc_based_on": cc_based_on,
                    "cc_role": cc_role,
                    "cc_employee_field": cc_employee_field,
                    "allow_revoke": allow_revoke,
                    "allow_sendback": allow_sendback,
                    "form_for_approval": form_for_approval,
                    "form_for_rejection": form_for_rejection,
                    "todo_category": todo_category,
                },
            ).insert(ignore_permissions=True)
            tracker.current_approval_step += 1
            tracker.save()
            continue
        else:
            break

    # End of approval stages
    if tracker.current_approval_step >= len(tracker.approval_stages):
        tracker.status = "Approved"
        tracker.save()
        task = update_task_status(tracker.task, task_states.COMPLETED)
        next_action_nodes = get_next_action_nodes(task.target_node_id)
        for next_node in next_action_nodes:
            create_new_task(task.workflow, next_node.id, tracker.task, task.name)
        queue_execute_pending_tasks()

# This function retrieves the recipients for post-action emails based on the approval log and tracker
def get_post_action_recipients(tracker, approval_log, target_type):
    recipients = []

    if target_type == "Owner":
        doc = frappe.get_doc(tracker.doc_type, tracker.doc_name)
        user_id=get_user_from_doc(tracker.doc_type, tracker.doc_name)
        if user_id and user_id != "Administrator":
                recipients.append(user_id)


    elif target_type == "Previous Approver":
        # find the last approval log before current that has status Approved
        prev_logs = [
            log
            for log in tracker.approval_logs
            if log.name != approval_log.name and log.status == "Approved"
        ]
        if prev_logs:
            prev_user = prev_logs[-1].user
            if prev_user and prev_user != "Administrator":
                recipients.append(prev_user)

    elif target_type == "Current Approver":
        if approval_log.user and approval_log.user != "Administrator":
            recipients.append(approval_log.user)

    elif target_type == "Next Approver":
        # Find current stage index based on approval_log
        current_stage_idx = None

        approval_log_index = approval_log.idx
        if len(tracker.approval_stages) > approval_log_index:
            next_stage = tracker.approval_stages[approval_log_index]
            if next_stage:
                approver_type = next_stage.get("approver_type")
                if approver_type == "User":
                    user = next_stage.get("user")
                    if user and user != "Administrator":
                        recipients.append(user)

                elif approver_type == "Role":
                    role_users = frappe.get_all(
                        "Has Role",
                        filters={"role": next_stage.get("role")},
                        fields=["parent"],
                    )
                    recipients.extend(
                        [r.parent for r in role_users if r.parent != "Administrator"]
                    )

                elif approver_type == "Field":
                    doc = frappe.get_doc(tracker.doc_type, tracker.doc_name)
                    field_user = doc.get(next_stage.get("user_field"))
                    if field_user and field_user != "Administrator":
                        recipients.append(field_user)

                elif approver_type == "Employee Doc Field":
                    u = next_stage.get("employee_doc_field")
                    user=get_employee_or_user_field(tracker.doc_type,tracker.doc_name,u)
                    if user and user != "Administrator":
                        recipients.append(user)

                elif approver_type == "Level":
                    metrix_doc = frappe.get_doc(
                        "Approval Policy Matrix", tracker.approval_matrix
                    )
                    employee = (
                        fetch_employee_from_doc(
                            tracker.doc_type,
                            tracker.doc_name,
                            metrix_doc.select_employee_field,
                        )
                        if metrix_doc.parent_employee_link_field == "doc"
                        else fetch_employee_from_linked_doc(
                            tracker.doc_type,
                            tracker.doc_name,
                            metrix_doc.select_employee_field,
                            metrix_doc.parent_employee_link_field,
                        )
                    )
                    if employee:
                        user = fetch_reporting_manager_user(
                            employee, next_stage.get("level")
                        )
                        if user and user != "Administrator":
                            recipients.append(user)

    return list(set(recipients))
EMPLOYEE_FIELDNAME_GUESSES = ("employee", "employee_id", "emp", "emp_id")
def get_employee_from_doc(doctype, docname):
    if not doctype or not docname:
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
    if not employee_field:
        return None
    return frappe.db.get_value(doctype, docname, employee_field)

# This function sends a custom post-action email based on the approval log and tracker
def send_custom_post_action_email(tracker, approval_log, recipients, action_status):
    # No email for send back
    if (action_status or "").strip().lower() == "send back":
        return

    if isinstance(recipients, str):
        recipients = [r.strip() for r in recipients.split(",") if r.strip()]
    recipients = list({r for r in (recipients or []) if r and r != "Administrator"})

    if not recipients:
        return

    cc_recipients = []
    if getattr(approval_log, "cc_applicable", 0):
        if approval_log.cc_based_on == "Role" and approval_log.cc_role:
            role_users = frappe.get_all(
                "Has Role",
                filters={"role": approval_log.cc_role, "parenttype": "User"},
                fields=["parent"],
            )
            cc_recipients.extend([r.parent for r in role_users if r.parent and r.parent != "Administrator"])

        elif approval_log.cc_based_on == "Employee Field" and approval_log.cc_employee_field:
            # prevent UnboundLocalError
            employee_id = get_employee_from_doc(tracker.doc_type, tracker.doc_name)
            holder = None
            if employee_id:
                holder = frappe.db.get_value("Employee", employee_id, approval_log.cc_employee_field)
            if holder:
                user = holder if frappe.db.exists("User", holder) else frappe.db.get_value("Employee", holder, "user_id")
                if user and user != "Administrator":
                    cc_recipients.append(user)

    cc_recipients = list({u for u in cc_recipients if u})

    # Choose template; bail out if missing
    email_template_name = approval_log.email_template if action_status == "approved" else approval_log.rejection_email_template
    if not email_template_name:
        return

    template_doc = frappe.get_cached_doc("Email Template", email_template_name)

    context = {
        "doc": frappe.get_doc(tracker.doc_type, tracker.doc_name),
        "tracker": tracker,
        "approval_log": approval_log,
    }
    subject = frappe.render_template(template_doc.subject or "", context)
    content = frappe.render_template(template_doc.response or "", context)
    kwargs = {
        "recipients": ", ".join(recipients),
        "subject": subject,
        "content": content,
        "doctype": tracker.doc_type,
        "name": tracker.doc_name,
        "communication_medium": "Email",
        "send_email": True,
    }
    if cc_recipients:
        kwargs["cc"] = cc_recipients
    create_email(**kwargs)

# This function triggers a conversation for form submission
def trigger_form_conversation(formio_data, user_id, on_submit):
    session_id = str(uuid.uuid4())  # Always new session for each action
    conversation = frappe.get_doc(
        {
            "doctype": "CNA Conversation",
            "status": "pending",
            "user": user_id,
            "session": session_id,
            "id": str(uuid.uuid4()),
            "author": "Bot",
            "message_type": "Form",
            "message": json.dumps(
                {
                    "form": json.loads(formio_data) if formio_data else {},
                    "on_submit": on_submit,
                },
                indent=2,
                default=str,
            ),
        }
    )
    conversation.insert(ignore_permissions=True)
    return session_id

@frappe.whitelist()
def revoke_event(doctype, docname, data):
    try:
        if not doctype or not docname:
            return {"ok": False, "error": "missing_doctype_or_docname"}
        # Normalize `data` to dict
        if isinstance(data, str):
            try:
                data = frappe.parse_json(data)
            except Exception:
                import json
                data = json.loads(data)
        if not isinstance(data, dict):
            return {"ok": False, "error": "invalid_data_payload"}

        todo_name = data.get("name") or data.get("todo") or data.get("todo_name")
        if not todo_name:
            return {"ok": False, "error": "missing_todo_reference"}

        if not frappe.db.exists("ToDo", todo_name):
            return {"ok": False, "error": "todo_not_found", "todo": todo_name}

        # Cancel ToDo
        todo_doc = frappe.get_doc("ToDo", todo_name)
        todo_doc.db_set("status", "Cancelled")

        # Find Approval Log Entry by ToDo reference
        log_name = frappe.db.get_value(
            "Approval Log Entry",
            {"todo_reference": todo_doc.name},
            "name",
        )
        if not log_name:
            return {"ok": False, "error": "approval_log_not_found", "todo": todo_doc.name}

        # Reject log
        frappe.db.set_value("Approval Log Entry", log_name, "status", "Rejected")

        # Revoke tracker (parent of log)
        tracker_name = frappe.db.get_value("Approval Log Entry", log_name, "parent")
        if not tracker_name or not frappe.db.exists("Approval Tracker", tracker_name):
            return {
                "ok": False,
                "error": "tracker_not_found",
                "log": log_name,
            }

        frappe.db.set_value("Approval Tracker", tracker_name, "status", "Revoked")

        return {
            "ok": True,
            "message": "revoked",
            "todo": todo_doc.name,
            "log": log_name,
            "tracker": tracker_name,
        }

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "revoke_event failed")
        return {"ok": False, "error": "unexpected_error", "detail": str(e)}

def get_permitted_revoke_docs(doctype=None, docname=None):
    filters = {
        'custom_approval_type': ("in", ["Multi Actions", "Approval Matrix"]),
        'status': "Open",
        'custom_allow_revoke': 1
    }
    if doctype: filters["reference_type"] = doctype
    if docname: filters["reference_name"] = docname
    return frappe.get_all("ToDo", filters=filters, fields=['*'], order_by="creation")

def is_for_current_user(todo_action):
    user_id = frappe.session.user
    if todo_action.reference_type and todo_action.reference_name:
        employee_user_id=get_user_from_doc(todo_action.reference_type, todo_action.reference_name)
        if user_id == employee_user_id:
            return True
    
# This function returns the first action that is permitted to be revoked
@frappe.whitelist()
def get_permitted_revoke_actions(doctype, docname):
    action_list = get_permitted_revoke_docs(doctype, docname)
    if not len(action_list):
        return
    for action in action_list:
        if is_for_current_user(action):
            return action

@frappe.whitelist()
def get_doctype_list():
    action_list = get_permitted_revoke_docs()
    actions_visible_doctypes = [a.reference_type for a in action_list]
    return list(set(actions_visible_doctypes))

def get_resubmit_list():
    action_list=frappe.get_all("Approval Tracker", filters={"status":"Send Back"}, fields=['*'], order_by="creation")
    return action_list
    
@frappe.whitelist()
def get_permitted_resubmit_approval_list():
    action_list= get_resubmit_list()
    action_visible_sendback_doctypes = [a.doc_type for a in action_list]
    return list(set(action_visible_sendback_doctypes))

@frappe.whitelist()
def get_permitted_resubmit_approval(doctype, docname):
    current_session_user=frappe.session.user
    user=get_user_from_doc(doctype, docname)
    if current_session_user != user:
        return
    return frappe.get_all("Approval Tracker", filters={"status":"Send Back","doc_type":doctype,"doc_name":docname}, fields=['*'], order_by="creation")


def latest_sendback_log(tracker_doc):
    rows = tracker_doc.get("approval_logs") or []
    sendbacks = [r for r in rows if (r.get("status") or "").lower() == "send back"]
    if not sendbacks:
        return None
    sendbacks.sort(key=lambda r: (r.get("creation") or "", r.get("idx") or 0), reverse=True)
    return sendbacks[0]

def duplicate_todo_open(old_todo_name, tracker_doc):
    if old_todo_name and frappe.db.exists("ToDo", old_todo_name):
        old = frappe.get_doc("ToDo", old_todo_name)
        new_todo = frappe.copy_doc(old)
        new_todo.name = None
        new_todo.docstatus = 0
        new_todo.status = "Open"
        new_todo.custom_selected_doctype_action= None
        new_todo.insert(ignore_permissions=True)
        return new_todo.name
    todo = frappe.new_doc("ToDo")
    todo.status = "Open"
    todo.priority = "Medium"
    todo.description = frappe._("Approval required for {0} {1}").format(tracker_doc.doc_type, tracker_doc.doc_name)
    todo.reference_type = tracker_doc.doc_type or "Approval Tracker"
    todo.reference_name = tracker_doc.doc_name or tracker_doc.name
    if tracker_doc.get("todo_category"):
        todo.todo_category = tracker_doc.get("todo_category")
    todo.insert(ignore_permissions=True)
    return todo.name

@frappe.whitelist()
def resubmit_approval_event(doctype, docname, data):
    payload = frappe.parse_json(data) if isinstance(data, str) else (data or [])
    if not isinstance(payload, list):
        frappe.throw(frappe._("Payload must be a list"))
    results, errors = [], []
    for row in payload:
        try:
            tracker_name = row.get("name") or frappe.db.get_value(
                "Approval Tracker",
                {"doc_type": row.get("doc_type") or doctype, "doc_name": row.get("doc_name") or docname, "status": "Send Back"},
                "name",
            )
            if not tracker_name:
                errors.append({"input": row, "error": "No 'Send Back' tracker found"})
                continue
            tracker = frappe.get_doc("Approval Tracker", tracker_name)
            log = latest_sendback_log(tracker)
            if not log:
                errors.append({"tracker": tracker.name, "error": "No 'Send Back' log found"})
                continue
            new_todo = duplicate_todo_open(log.get("todo_reference"), tracker)
            log.status = "Pending"
            log.approval_time = None
            log.todo_reference = new_todo
            tracker.status = "Pending"
            tracker.save(ignore_permissions=True)
            results.append({
                "tracker": tracker.name,
                "log_name": log.get("name"),
                "new_todo": new_todo,
                "status": tracker.status,
            })
        except Exception as e:
            errors.append({"input": row, "error": str(e)})
    frappe.db.commit()
    return {"ok": bool(results), "updated": results, "errors": errors}
