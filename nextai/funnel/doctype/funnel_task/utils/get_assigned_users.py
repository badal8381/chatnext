import frappe


def get_assigned_users(doctype, doc_name):
    assigned_users = frappe.get_all(
        "ToDo",
        fields=["allocated_to"],
        filters={
            "reference_type": doctype,
            "reference_name": doc_name,
            "status": ("=", "Open"),
        },
        pluck="allocated_to",
    )
    return list(set(assigned_users))
