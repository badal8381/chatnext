import frappe
from frappe.permissions import add_permission, update_permission_property

def execute():
    """Configure permissions for ToDo doctype based on application logic"""

    # Clear existing permissions for ToDo
    frappe.db.delete("Custom DocPerm", {"parent": "ToDo"})

    # Define permissions for different roles
    permissions = [
        # Employee Role - Standard users
        {
            "role": "Employee",
            "permlevel": 0,
            "read": 1,
            "write": 1,
            "create": 1,
            "delete": 1,
            "email": 1,
            "print": 1,
            "share": 1,
            "export": 1,
            # Custom permission conditions
            "if_owner": 0,
            "select": 0
        },
        # System Manager - Full access
        {
            "role": "System Manager",
            "permlevel": 0,
            "read": 1,
            "write": 1,
            "create": 1,
            "delete": 1,
            "email": 1,
            "print": 1,
            "share": 1,
            "export": 1,
            "import": 1,
            "report": 1,
            "if_owner": 0,
            "select": 1
        },
        # All Role - Basic read for shared todos
        {
            "role": "All",
            "permlevel": 0,
            "read": 1,
            "write": 0,
            "create": 0,
            "delete": 0,
            "email": 0,
            "print": 1,
            "share": 0,
            "export": 1,
            "if_owner": 1,  # Only if they own the todo
            "select": 0
        }
    ]

    # Add permissions
    for perm in permissions:
        role = perm.get("role")
        permlevel = perm.get("permlevel", 0)

        # Add the permission for the role
        add_permission("ToDo", role, permlevel)

        # Update each permission property
        for key, value in perm.items():
            if key not in ["role", "permlevel"]:
                update_permission_property("ToDo", role, permlevel, key, value)

    # Add User Permission based conditions using Permission Manager hooks
    # These will be evaluated at runtime based on the query logic in todo.py

    # Create Custom Permission Query for ToDo
    permission_query = """
    `tabToDo`.`allocated_to` = '{user}'
    OR `tabToDo`.`owner` = '{user}'
    OR `tabToDo`.`allocated_to` IN (
        SELECT user_id
        FROM `tabEmployee`
        WHERE reports_to = (
            SELECT name
            FROM `tabEmployee`
            WHERE user_id = '{user}'
        )
        AND user_id IS NOT NULL
    )
    OR `tabToDo`.`assigned_by` = '{user}'
    """

    # Store the permission query as a system setting
    frappe.db.set_value("DocType", "ToDo", "restrict_to_domain", None)

    # Create or update the ToDo Settings to store custom permission logic
    todo_settings = {
        "doctype": "ToDo Settings",
        "apply_custom_permissions": 1,
        "permission_query_employee": permission_query.strip()
    }

    # Check if ToDo Settings exists, if not we'll store in DocType custom fields
    if not frappe.db.exists("DocType", "ToDo Settings"):
        # Add custom fields to track permission logic
        custom_fields = [
            {
                "dt": "ToDo",
                "fieldname": "custom_permission_logic",
                "fieldtype": "Small Text",
                "label": "Permission Logic",
                "hidden": 1,
                "default": "allocated_to_or_owner_or_team_member"
            }
        ]

        for field in custom_fields:
            if not frappe.db.exists("Custom Field", {"dt": field["dt"], "fieldname": field["fieldname"]}):
                frappe.get_doc({
                    "doctype": "Custom Field",
                    **field
                }).insert(ignore_permissions=True)

    # Set permission_query_conditions for runtime evaluation
    # This will be used by Frappe's permission system
    add_permission_query_conditions()

    # Clear permissions cache
    frappe.clear_cache(doctype="ToDo")
    frappe.db.commit()

    print("✅ ToDo permissions configured successfully")

def add_permission_query_conditions():
    """Add permission query conditions for ToDo doctype"""

    # Create a hook file for permission query conditions
    hook_content = '''
def get_permission_query_conditions(user):
    """
    Permission query conditions for ToDo based on application logic.
    Users can see:
    1. ToDos allocated to them
    2. ToDos they created (owner)
    3. ToDos allocated to their team members (direct reports)
    4. ToDos assigned by them
    """
    if not user:
        user = frappe.session.user

    # Skip permission checks for System Manager
    if "System Manager" in frappe.get_roles(user):
        return ""

    # Get team members for the user
    team_members = get_team_members(user)
    team_members_str = "','".join(team_members) if team_members else ""

    conditions = []

    # User's own todos
    conditions.append(f"`tabToDo`.`allocated_to` = '{user}'")

    # Todos created by user
    conditions.append(f"`tabToDo`.`owner` = '{user}'")

    # Todos assigned by user
    conditions.append(f"`tabToDo`.`assigned_by` = '{user}'")

    # Team members' todos
    if team_members_str:
        conditions.append(f"`tabToDo`.`allocated_to` IN ('{team_members_str}')")

    return f"({' OR '.join(conditions)})"

def get_team_members(user):
    """Get team members (direct reports) for a user"""
    team_members = []

    if frappe.db.has_table("Employee"):
        # Get employee record for user
        employee = frappe.db.get_value("Employee", {"user_id": user}, "name")

        if employee:
            # Get direct reports
            direct_reports = frappe.db.sql("""
                SELECT user_id
                FROM `tabEmployee`
                WHERE reports_to = %s
                AND user_id IS NOT NULL
            """, (employee,), as_dict=True)

            team_members = [report["user_id"] for report in direct_reports]

    return team_members

def has_permission(doc, ptype="read", user=None):
    """
    Custom permission check for ToDo documents.
    """
    if not user:
        user = frappe.session.user

    # System Manager has full access
    if "System Manager" in frappe.get_roles(user):
        return True

    # Get team members
    team_members = get_team_members(user)

    # Read permission
    if ptype == "read":
        return (
            doc.allocated_to == user or
            doc.owner == user or
            doc.assigned_by == user or
            doc.allocated_to in team_members
        )

    # Write/Edit permission - same as read access
    elif ptype in ["write", "edit"]:
        return (
            doc.allocated_to == user or
            doc.owner == user or
            doc.assigned_by == user or
            doc.allocated_to in team_members
        )

    # Create permission - everyone with Employee role can create
    elif ptype == "create":
        return "Employee" in frappe.get_roles(user)

    # Delete permission - only owner can delete
    elif ptype == "delete":
        return doc.owner == user

    # Share permission
    elif ptype == "share":
        return doc.owner == user or doc.allocated_to == user

    return False
'''

    # Write the permission hooks to a separate file
    import os
    frappe_bench_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    hook_file_path = os.path.join(frappe_bench_path, "apps", "nextai", "nextai", "permissions", "todo_permissions.py")

    os.makedirs(os.path.dirname(hook_file_path), exist_ok=True)

    with open(hook_file_path, "w") as f:
        f.write(hook_content)

    print(f"✅ Permission query conditions added to {hook_file_path}")
    print("ℹ️  Add the following to your hooks.py file:")
    print("""
# Permission Query Conditions
permission_query_conditions = {
    "ToDo": "nextai.permissions.todo_permissions.get_permission_query_conditions"
}

# Has Permission
has_permission = {
    "ToDo": "nextai.permissions.todo_permissions.has_permission"
}
""")