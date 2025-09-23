import frappe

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