from erpnext.crm.utils import get_open_activities


def get_assigned_users(doctype, doc_name):
    assignments = get_open_activities(doctype, doc_name)
    return assignments.get("tasks") or []
