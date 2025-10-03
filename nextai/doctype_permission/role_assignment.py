import frappe
from frappe.utils.safe_exec import safe_exec


def on_doc_change(doc, event):
    permissions_applicable = frappe.db.sql(
        """
            select name from `tabDocType Permission`
            where ref_doctype = %(ref_doctype)s and
            (testing = 1 or docstatus = 1)
        """, {"ref_doctype": doc.doctype}, pluck=True
    )
    if not permissions_applicable:
        return

    applicable_assignment_rules = frappe.get_all(
        "Auto Role Assignment Rule", filters={
            'parentfield': 'role_assignment_rules',
            'parenttype': 'DocType Permission',
            'parent': ('in', permissions_applicable)
        }, fields=['*']
    )
    if not applicable_assignment_rules:
        return

    # {user: role[]}
    expected_user_roles = {}
    for role_assignment_rule in applicable_assignment_rules:
        py_script = role_assignment_rule.script
        _locals = {"doc": doc, "user_id": None, "user_ids": []}
        safe_exec(py_script, None, _locals)
        if _locals["user_id"]:
            user_id = _locals['user_id']
            if user_id not in expected_user_roles:
                expected_user_roles[user_id] = []
            expected_user_roles[user_id].append(role_assignment_rule.role)
        if _locals["user_ids"]:
            user_ids = _locals['user_ids']
            if isinstance(user_ids, list):
                for user_id in user_ids:
                    if user_id not in expected_user_roles:
                        expected_user_roles[user_id] = []
                    expected_user_roles[user_id].append(role_assignment_rule.role)

    for user_id in expected_user_roles:
        user_roles = set(frappe.get_roles(user_id))
        expected_roles = set(expected_user_roles[user_id])
        new_roles = expected_roles - user_roles
        if not new_roles:
            continue
        doc = frappe.get_doc("User", user_id)
        for role in new_roles:
            doc.append("roles", {"role": role})
        doc.save(ignore_permissions=True)
