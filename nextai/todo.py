import calendar
import json

import frappe
from frappe import _
from frappe.auth import today
from frappe.database.database import getdate
from frappe.utils import get_time, relativedelta
from datetime import datetime, timedelta, time
from nextai.personal_whatsapp_integration.doctype.cn_pw_whatsapp_session.cn_pw_whatsapp_session import (
    check_is_system_manager,
)


def set_task_list(self, method):
    pass
    # if self.custom_day_list:
    #     for i in eval(self.custom_day_list):
    #         self.append("custom_days",{
    #             "day":i
    #         })
    # if self.custom_reminders_list:
    #     for i in eval(self.custom_reminders_list):
    #         self.append("custom_reminders",{
    #             "time":i.get("time"),
    #             "unit":i.get("unit")
    #         })

    # if not self.custom_day_list:
    #     day=[]
    #     for i in self.custom_days:
    #         day.append(i.day)
    #     self.custom_day_list=str(day)
    # if not self.custom_reminders_list:
    #     remind=[]
    #     for i in self.custom_reminders:
    #         remind.append({"time":i.time,"unit":i.unit})
    #     self.custom_reminders_list=str(remind)


def create_repeat_event(self, method):
    todo = frappe.db.get_value("ToDo", {"custom_parent_todo": self.name}, ['name'])
    if not todo:
        if self.custom_event_set:
            if self.custom_frequency == "Day":
                if self.custom_ends == "Never":
                    # Set the start date (2 days from today) and end date (1 year from today)
                    start_date = getdate(self.date) + timedelta(days=self.custom_interval)
                    end_date = getdate(self.date) + timedelta(days=365)
                    # Loop to create a ToDo every 2 days until the end date
                    while start_date <= end_date:
                        remainders = []
                        for i in self.custom_reminders:
                            remainders.append({"unit": i.unit, "time": i.time})
                        due_date = datetime.combine(start_date, get_time(self.date))
                        doc = frappe.get_doc({
                            "doctype": "ToDo",
                            "description": self.description,
                            "status": "Open",
                            "priority": self.priority,
                            "custom_todo_type": self.custom_todo_type,
                            "custom_allocated_name": self.custom_allocated_name,
                            "custom_subject": self.custom_subject,
                            "allocated_to": self.allocated_to,
                            "date": due_date,
                            "custom_reminders": remainders,
                            "custom_parent_todo": self.name,
                            "custom_remainders": self.custom_remainders

                        })
                        doc.insert(ignore_permissions=True)
                        frappe.db.commit()

                        # Increment the date by 2 days
                        start_date += timedelta(days=self.custom_interval)
                elif self.custom_ends == "On":
                    # Set the start date (2 days from today) and end date (1 year from today)
                    start_date = getdate(self.date) + timedelta(days=self.custom_interval)
                    end_date = self.custom_end_date
                    # Loop to create a ToDo every 2 days until the end date
                    while getdate(start_date) <= getdate(end_date):
                        due_date = datetime.combine(start_date, get_time(self.date))

                        remainders = []
                        for i in self.custom_reminders:
                            remainders.append({"unit": i.unit, "time": i.time})
                        doc = frappe.get_doc({
                            "doctype": "ToDo",
                            "description": self.description,
                            "status": "Open",
                            "priority": self.priority,
                            "custom_todo_type": self.custom_todo_type,
                            "custom_allocated_name": self.custom_allocated_name,
                            "custom_subject": self.custom_subject,
                            "allocated_to": self.allocated_to,
                            "date": due_date,
                            "custom_reminders": remainders,
                            "custom_parent_todo": self.name,
                            "custom_remainders": self.custom_remainders

                        })
                        doc.insert(ignore_permissions=True)
                        frappe.db.commit()

                        # Increment the date by 2 days
                        start_date += timedelta(days=self.custom_interval)
                elif self.custom_ends == "After":
                    # Set the start date (2 days from today)
                    start_date = getdate(self.date) + timedelta(days=self.custom_interval)

                    # Define the number of repetitions
                    repeat_count = self.custom_occurences

                    # Loop to create a ToDo every 2 days for 30 times
                    for i in range(repeat_count):
                        due_date = datetime.combine(start_date, get_time(self.date))

                        remainders = []
                        for i in self.custom_reminders:
                            remainders.append({"unit": i.unit, "time": i.time})
                        doc = frappe.get_doc({
                            "doctype": "ToDo",
                            "description": self.description,
                            "status": "Open",
                            "priority": self.priority,
                            "custom_todo_type": self.custom_todo_type,
                            "custom_allocated_name": self.custom_allocated_name,
                            "custom_subject": self.custom_subject,
                            "allocated_to": self.allocated_to,
                            "date": due_date,
                            "custom_reminders": remainders,
                            "custom_parent_todo": self.name,
                            "custom_remainders": self.custom_remainders

                        })
                        doc.insert(ignore_permissions=True)
                        frappe.db.commit()

                        # Increment the date by 2 days
                        start_date += timedelta(days=self.custom_interval)

            if self.custom_frequency == "Year":
                if self.custom_ends == "Never":
                    # Set the start date (2 days from today) and end date (1 year from today)
                    start_date = getdate(self.date) + relativedelta(years=self.custom_interval)
                    end_date = getdate(self.date) + timedelta(days=3650)

                    # Loop to create a ToDo every 2 days until the end date
                    while start_date <= end_date:
                        due_date = datetime.combine(start_date, get_time(self.date))
                        remainders = []
                        for i in self.custom_reminders:
                            remainders.append({"unit": i.unit, "time": i.time})
                        doc = frappe.get_doc({
                            "doctype": "ToDo",
                            "description": self.description,
                            "date": start_date,
                            "status": "Open",
                            "priority": self.priority,
                            "custom_todo_type": self.custom_todo_type,
                            "custom_allocated_name": self.custom_allocated_name,
                            "custom_subject": self.custom_subject,
                            "allocated_to": self.allocated_to,
                            "date": due_date,
                            "custom_reminders": remainders,
                            "custom_parent_todo": self.name,
                            "custom_remainders": self.custom_remainders

                        })
                        doc.insert(ignore_permissions=True)
                        frappe.db.commit()

                        # Increment the date by 2 days
                        start_date += relativedelta(years=self.custom_interval)
                elif self.custom_ends == "After":
                    start_date = getdate(self.date) + relativedelta(years=self.custom_interval)

                    # Define the number of repetitions
                    repeat_count = self.custom_occurences

                    # Loop to create a ToDo every 2 days for 30 times
                    for i in range(repeat_count):
                        due_date = datetime.combine(start_date, get_time(self.date))
                        remainders = []
                        for i in self.custom_reminders:
                            remainders.append({"unit": i.unit, "time": i.time})
                        doc = frappe.get_doc({
                            "doctype": "ToDo",
                            "description": self.description,
                            "date": start_date,
                            "status": "Open",
                            "priority": self.priority,
                            "custom_todo_type": self.custom_todo_type,
                            "custom_allocated_name": self.custom_allocated_name,
                            "custom_subject": self.custom_subject,
                            "allocated_to": self.allocated_to,
                            "date": due_date,
                            "custom_reminders": remainders,
                            "custom_parent_todo": self.name,
                            "custom_remainders": self.custom_remainders

                        })
                        doc.insert(ignore_permissions=True)
                        frappe.db.commit()

                        start_date += relativedelta(years=self.custom_interval)


                elif self.custom_ends == "On":

                    start_date = getdate(self.date) + relativedelta(years=self.custom_interval)
                    end_date = getdate(self.custom_end_date)

                    while getdate(start_date) <= end_date:
                        due_date = datetime.combine(start_date, get_time(self.date))
                        remainders = []
                        for i in self.custom_reminders:
                            remainders.append({"unit": i.unit, "time": i.time})
                        doc = frappe.get_doc({
                            "doctype": "ToDo",
                            "description": self.description,
                            "date": start_date,
                            "status": "Open",
                            "priority": self.priority,
                            "custom_todo_type": self.custom_todo_type,
                            "custom_allocated_name": self.custom_allocated_name,
                            "custom_subject": self.custom_subject,
                            "allocated_to": self.allocated_to,
                            "date": due_date,
                            "custom_reminders": remainders,
                            "custom_parent_todo": self.name,
                            "custom_remainders": self.custom_remainders

                        })
                        doc.insert(ignore_permissions=True)
                        frappe.db.commit()

                        start_date += relativedelta(years=self.custom_interval)

            if self.custom_frequency == "Week":
                if self.custom_ends == "Never":
                    """Creates ToDo tasks every 2 weeks on Sat and Sun for 1 year"""
                    start_date = getdate(self.date) + timedelta(weeks=int(self.custom_interval))
                    end_date = getdate(self.date) + timedelta(weeks=52)  # 1 year

                    days = {"Mon": 0, "Tue": 1, "Wed": 2, "Thu": 3, "Fri": 4, "Sat": 5, "Sun": 6}

                    current_date = start_date

                    while current_date <= end_date:
                        todo_dates = []

                        if str(current_date.strftime("%a")) not in self.custom_days:
                            for day in self.custom_days:
                                target_day = days[day.day]
                                delta_days = (target_day - current_date.weekday()) % 7
                                next_date = current_date + timedelta(days=delta_days)
                                todo_dates.append(next_date)
                        else:
                            for day in self.custom_days:
                                target_day = days[day.day]
                                delta_days = (target_day - current_date.weekday()) % 7
                                next_date = current_date + timedelta(days=delta_days)
                                todo_dates.append(next_date)

                        for todo_date in todo_dates:
                            due_date = datetime.combine(todo_date, get_time(self.date))
                            remainders = []
                            for i in self.custom_reminders:
                                remainders.append({"unit": i.unit, "time": i.time})
                            doc = frappe.get_doc({
                                "doctype": "ToDo",
                                "description": self.description,
                                "date": todo_date,
                                "status": "Open",
                                "priority": self.priority,
                                "custom_todo_type": self.custom_todo_type,
                                "custom_allocated_name": self.custom_allocated_name,
                                "custom_subject": self.custom_subject,
                                "allocated_to": self.allocated_to,
                                "date": due_date,
                                "custom_reminders": remainders,
                                "custom_parent_todo": self.name,
                                "custom_remainders": self.custom_remainders

                            })
                            doc.insert(ignore_permissions=True)

                        current_date += timedelta(weeks=self.custom_interval)

                    frappe.db.commit()

                elif self.custom_ends == "After":
                    start_date = getdate(self.date) + timedelta(weeks=self.custom_interval)

                    days = {"Mon": 0, "Tue": 1, "Wed": 2, "Thu": 3, "Fri": 4, "Sat": 5, "Sun": 6}

                    current_date = start_date
                    # Define the number of repetitions
                    repeat_count = self.custom_occurences

                    # Loop to create a ToDo every 2 days for 30 times
                    for i in range(repeat_count):
                        todo_dates = []
                        if str(current_date.strftime("%a")) not in self.custom_days:
                            for day in self.custom_days:
                                target_day = days[day.day]
                                delta_days = (target_day - current_date.weekday()) % 7
                                next_date = current_date + timedelta(days=delta_days)
                                todo_dates.append(next_date)
                        else:
                            for day in self.custom_days:
                                target_day = days[day.day]
                                delta_days = (target_day - current_date.weekday()) % 7
                                next_date = current_date + timedelta(days=delta_days)
                                todo_dates.append(next_date)

                        for todo_date in todo_dates:
                            due_date = datetime.combine(todo_date, get_time(self.date))
                            remainders = []
                            for i in self.custom_reminders:
                                remainders.append({"unit": i.unit, "time": i.time})
                            doc = frappe.get_doc({
                                "doctype": "ToDo",
                                "description": self.description,
                                "status": "Open",
                                "priority": self.priority,
                                "custom_todo_type": self.custom_todo_type,
                                "custom_allocated_name": self.custom_allocated_name,
                                "custom_subject": self.custom_subject,
                                "allocated_to": self.allocated_to,
                                "date": due_date,
                                "custom_reminders": remainders,
                                "custom_parent_todo": self.name,
                                "custom_remainders": self.custom_remainders

                            })
                            doc.insert(ignore_permissions=True)

                        current_date += timedelta(weeks=self.custom_interval)

                    frappe.db.commit()
                elif self.custom_ends == "On":
                    start_date = getdate(self.date) + timedelta(weeks=self.custom_interval)
                    end_date = getdate(self.custom_end_date)

                    days = {"Mon": 0, "Tue": 1, "Wed": 2, "Thu": 3, "Fri": 4, "Sat": 5, "Sun": 6}

                    current_date = start_date

                    while current_date <= end_date:
                        todo_dates = []

                        for day in self.custom_days:
                            target_day = days[day.day]
                            delta_days = (target_day - current_date.weekday()) % 7
                            next_date = current_date + timedelta(days=delta_days)
                            todo_dates.append(next_date)

                        for todo_date in todo_dates:
                            due_date = datetime.combine(todo_date, get_time(self.date))

                            remainders = []
                            for i in self.custom_reminders:
                                remainders.append({"unit": i.unit, "time": i.time})
                            doc = frappe.get_doc({
                                "doctype": "ToDo",
                                "description": self.description,
                                "date": todo_date,
                                "status": "Open",
                                "priority": self.priority,
                                "custom_todo_type": self.custom_todo_type,
                                "custom_allocated_name": self.custom_allocated_name,
                                "custom_subject": self.custom_subject,
                                "allocated_to": self.allocated_to,
                                "date": due_date,
                                "custom_reminders": remainders,
                                "custom_parent_todo": self.name,
                                "custom_remainders": self.custom_remainders

                            })
                            doc.insert(ignore_permissions=True)
                        current_date += timedelta(weeks=self.custom_interval)

                    frappe.db.commit()

            if self.custom_frequency == "Month":
                if self.custom_ends == "Never":
                    start_date = getdate(self.date) + relativedelta(months=int(self.custom_interval))
                    end_date = self.date + timedelta(days=365)  # 1 year

                    weekday_map = {"mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6}

                    current_date = start_date

                    while current_date <= end_date:
                        todo_dates = []

                        target_days = {weekday_map[(day.day).lower()] for day in self.custom_days}

                        # Generate dates
                        result_dates = [
                            f"{getdate(current_date).year}-{getdate(current_date).month:02d}-{day:02d}"
                            for day in range(1, calendar.monthrange(getdate(current_date).year,
                                                                    getdate(current_date).month)[1] + 1)
                            if calendar.weekday(getdate(current_date).year, getdate(current_date).month,
                                                day) in target_days
                        ]

                        for todo_date in result_dates:
                            due_date = datetime.combine(todo_date, get_time(self.date))
                            remainders = []
                            for i in self.custom_reminders:
                                remainders.append({"unit": i.unit, "time": i.time})
                            doc = frappe.get_doc({
                                "doctype": "ToDo",
                                "description": self.description,
                                "status": "Open",
                                "priority": self.priority,
                                "custom_todo_type": self.custom_todo_type,
                                "custom_allocated_name": self.custom_allocated_name,
                                "custom_subject": self.custom_subject,
                                "allocated_to": self.allocated_to,
                                "date": due_date,
                                "custom_reminders": remainders,
                                "custom_parent_todo": self.name,
                                "custom_remainders": self.custom_remainders

                            })
                            doc.insert(ignore_permissions=True)

                        current_date += timedelta(months=self.custom_interval)

                    frappe.db.commit()
                elif self.custom_ends == "After":
                    start_date = self.date

                    for i in range(self.custom_occurences):

                        target_days = {weekday_map[(day.day).lower()] for day in self.custom_days}

                        # Generate dates
                        result_dates = [
                            f"{getdate(current_date).year}-{getdate(current_date).month:02d}-{day:02d}"
                            for day in range(1, calendar.monthrange(getdate(current_date).year,
                                                                    getdate(current_date).month)[1] + 1)
                            if calendar.weekday(getdate(current_date).year, getdate(current_date).month,
                                                day) in target_days
                        ]

                        for todo_date in result_dates:
                            due_date = datetime.combine(todo_date, get_time(self.date))
                            remainders = []
                            for i in self.custom_reminders:
                                remainders.append({"unit": i.unit, "time": i.time})
                            doc = frappe.get_doc({
                                "doctype": "ToDo",
                                "description": self.description,
                                "status": "Open",
                                "priority": self.priority,
                                "custom_todo_type": self.custom_todo_type,
                                "custom_allocated_name": self.custom_allocated_name,
                                "custom_subject": self.custom_subject,
                                "allocated_to": self.allocated_to,
                                "date": due_date,
                                "custom_reminders": remainders,
                                "custom_parent_todo": self.name,
                                "custom_remainders": self.custom_remainders

                            })
                            doc.insert(ignore_permissions=True)

                        current_date += relativedelta(months=self.custom_interval)

                    frappe.db.commit()
                elif self.custom_ends == "On":
                    start_date = getdate(self.date) + relativedelta(months=self.custom_interval)
                    end_date = getdate(self.custom_end_date)

                    weekday_map = {"mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6}

                    current_date = start_date

                    while current_date <= end_date:
                        todo_dates = []

                        target_days = {weekday_map[(day.day).lower()] for day in self.custom_days}

                        # Generate dates
                        result_dates = [
                            f"{getdate(current_date).year}-{getdate(current_date).month:02d}-{day:02d}"
                            for day in range(1, calendar.monthrange(getdate(current_date).year,
                                                                    getdate(current_date).month)[1] + 1)
                            if calendar.weekday(getdate(current_date).year, getdate(current_date).month,
                                                day) in target_days
                        ]

                        for todo_date in result_dates:
                            due_date = datetime.combine(todo_date, get_time(self.date))
                            if getdate(todo_date) < getdate(end_date):
                                remainders = []
                                for i in self.custom_reminders:
                                    remainders.append({"unit": i.unit, "time": i.time})
                                doc = frappe.get_doc({
                                    "doctype": "ToDo",
                                    "description": self.description,
                                    "date": due_date,
                                    "status": "Open",
                                    "priority": self.priority,
                                    "custom_todo_type": self.custom_todo_type,
                                    "custom_allocated_name": self.custom_allocated_name,
                                    "custom_subject": self.custom_subject,
                                    "allocated_to": self.allocated_to,
                                    "custom_reminders": remainders,
                                    "custom_parent_todo": self.name,
                                    "custom_remainders": self.custom_remainders

                                })

                                doc.insert(ignore_permissions=True)

                        current_date += relativedelta(months=self.custom_interval)

                    frappe.db.commit()


def calculate_unit(self, method):
    """
    This function is used to calculate the remainder time and remainder unit according to the reminder unit selected.
    It creates a new doc in "ToDo Remainders" doctype with the calculated remainder time and remainder unit.
    """
    if self.custom_remainders:

        for i in self.custom_reminders:
            doc = frappe.new_doc("ToDo Remainders")
            date_obj = datetime.strptime(str(self.date), "%Y-%m-%d %H:%M:%S")

            doc.todo = self.name
            if i.unit == "hours":
                i.unit_conversion = i.time * 60
                doc.remainder = i.unit_conversion

                doc.remainder_time = date_obj - timedelta(minutes=i.unit_conversion)
            if i.unit == "days":
                i.unit_conversion = i.time * 24 * 60
                doc.remainder = i.unit_conversion
                doc.remainder_time = date_obj - timedelta(minutes=i.unit_conversion)
            if i.unit == "minutes":
                i.unit_conversion = i.time
                doc.remainder = i.unit_conversion
                doc.remainder_time = date_obj - timedelta(minutes=i.unit_conversion)
            doc.save(ignore_permissions=True)


# @frappe.cache()
def get_team_members(user):
    """
    Get a list of team members for the given user.

    This function first finds the employee for the given user. If the employee does not exist, it returns an empty list.

    Then it finds the manager for this employee. If the manager does not exist (i.e. the employee is a top-level manager), it returns a list with just this employee.

    Finally, it finds all employees that report to this manager and adds their user IDs to the list.

    The returned list contains the user IDs of all team members of the given user.

    Parameters
    ----------
    user : str
        The user ID to get the team members for.

    Returns
    -------
    list
        A list of user IDs, each representing a team member of the given user.
    """
    employee_doc = frappe.get_all(
        "Employee",
        filters={"user_id": user},
        fields=["name", "reports_to"]
    )

    if not employee_doc:
        return []

    first_employee = employee_doc[0]
    manager_name = first_employee["name"]
    reports_to = first_employee.get("reports_to")

    user_list = []

    if reports_to:
        manager_doc = frappe.get_all(
            "Employee",
            filters={"name": reports_to},
            fields=["user_id"]
        )
        if manager_doc and manager_doc[0].get("user_id"):
            user_list.append(manager_doc[0]["user_id"])

    team_members = frappe.get_all(
        "Employee",
        filters={"reports_to": manager_name},
        fields=["user_id"]
    )
    user_list.extend([member["user_id"] for member in team_members if member.get("user_id")])
    return user_list


@frappe.whitelist()
def get_todo_list(type: str, page: int = 1, page_size: int = 10, search: str = None, due_filter: str = None,
                  priority: str = None, todo_type_filter: str = None, allocated_to: str = None,
                  assigned_by: str = None, sort_by: str = None, sort_order: str = "desc"):
    """
    Fetches a list of TODO records based on the provided type, page, and filter options.

    Args:
        type (str): The type of TODO records to fetch. Valid options are "Team Todo" and "My Todo".
        page (int): The page number to fetch. Defaults to 1.
        page_size (int): The number of TODO records to fetch per page. Defaults to 10.
        search (str): An optional search string to filter TODO records by.
        due_filter (str): An optional filter for TODO records by due date.
                         Valid options are "Today", "Next 7 Days", "Next 30 Days", "Older", and "Over 30 Days".
        priority (str): An optional filter for TODO records by priority. Valid options are "Low", "Medium", and "High".
        todo_type_filter (str): An optional filter for TODO records by custom TODO type (JSON string).
        allocated_to (str): An optional filter for TODO records by allocated_to user email.
                           Can be a single email or JSON array of emails.
        assigned_by (str): An optional filter for TODO records by assigned_by user.
        sort_by (str): Field to sort by. Options: "modified", "creation", "date", "priority",
                      "allocated_to", "assigned_by", "custom_subject". Defaults to "modified".
        sort_order (str): Sort order - "asc" or "desc". Defaults to "desc".

    Returns:
        A JSON object with the following keys:
            - message (list): A list of TODO records matching the filter criteria.
            - total_pages (int): The total number of pages of TODO records.
            - total_count (int): The total number of TODO records matching the filter criteria.
            - current_page (int): The current page number being fetched.
    """
    try:
        user = frappe.session.user
        user_email = frappe.db.get_value("User", user, "email")
        team_members = get_team_members(user) or []
        filters = []
        or_filters = []

        # Base filters - exclude completed TODOs by default
        # Check if status field exists first
        todo_meta = frappe.get_meta("ToDo")
        field_names = [df.fieldname for df in todo_meta.get("fields")]

        if "status" in field_names:
            filters.append(["ToDo","status", "!=", "Closed"])

        if type == "Team Todo":
            if not team_members:
                return {
                    "message": [],
                    "total_pages": 0,
                    "total_count": 0,
                    "current_page": int(page)
                }
            filters.append(["ToDo","allocated_to", "in", team_members])

        elif type == "My Todo":
            # For "My Todo", we'll handle this differently since we need complex OR logic
            # We'll fetch and filter in Python for this case
            pass

        # Apply due date filters
        if "date" in field_names and due_filter:
            today = datetime.today()
            today_start = datetime.combine(today, time.min)
            today_end = datetime.combine(today, time.max)
            next_7_days = frappe.utils.add_days(today, 7)
            next_30_days = frappe.utils.add_days(today, 30)

            due_filters = {
                "Today": [["ToDo","date", ">=", today_start], ["ToDo","date", "<=", today_end]],
                "Next 7 Days": [["ToDo","date", ">=", today], ["ToDo","date", "<=", next_7_days]],
                "Next 30 Days": [["ToDo","date", ">=", today], ["ToDo","date", "<=", next_30_days]],
                "Older": [["ToDo","date", "<", today]],
                "Over 30 Days": [["ToDo","date", ">", next_30_days]]
            }

            if due_filter in due_filters:
                filters.extend(due_filters[due_filter])

        # Apply priority filter
        if priority:
            filters.append(["ToDo","priority", "=", priority])

        # Apply allocated_to filter (supports single value or array)
        if allocated_to:
            try:
                # Try to parse as JSON array
                allocated_to_list = json.loads(allocated_to)
                print(allocated_to_list)
                if isinstance(allocated_to_list, list):
                    # Only apply filter if list is not empty
                    if allocated_to_list:
                        filters.append(["ToDo","allocated_to", "in", allocated_to_list])
                    # If empty list, treat as None and don't add filter
                else:
                    filters.append(["ToDo","allocated_to", "=", allocated_to])
            except (json.JSONDecodeError, TypeError):
                # If not JSON, treat as single value
                filters.append(["ToDo","allocated_to", "=", allocated_to])

        # Apply assigned_by filter
        if assigned_by:
            try:
                # Check if it's a JSON array
                assigned_by_list = json.loads(assigned_by)
                if isinstance(assigned_by_list, list):
                    # Only apply filter if list is not empty
                    if assigned_by_list:
                        # If you want to support multiple assigned_by values
                        filters.append(["ToDo","assigned_by", "in", assigned_by_list])
                    # If empty list, treat as None and don't add filter
                else:
                    filters.append(["ToDo","assigned_by", "=", assigned_by])
            except (json.JSONDecodeError, TypeError):
                # If not JSON, treat as single value
                filters.append(["ToDo","assigned_by", "=", assigned_by])

        # Apply todo type filter
        if todo_type_filter:
            try:
                todo_types = json.loads(todo_type_filter)
                if isinstance(todo_types, list) and todo_types:
                    filters.append(["ToDo","custom_todo_type", "in", todo_types])
            except json.JSONDecodeError:
                frappe.log_error(f"Invalid todo_type_filter JSON: {todo_type_filter}", "get_todo_list_error")

        # Calculate pagination
        limit_start = (int(page) - 1) * int(page_size)
        limit_page_length = int(page_size)

        # Determine sorting
        valid_sort_fields = {
            "modified": "modified",
            "creation": "creation",
            "date": "date",
            "priority": "priority",
            "allocated_to": "allocated_to",
            "assigned_by": "assigned_by",
            "custom_subject": "custom_subject",
            "status": "status"
        }

        # Default sort field
        sort_field = valid_sort_fields.get(sort_by, "modified")

        # Validate and set sort order
        if sort_order not in ["asc", "desc"]:
            sort_order = "desc"

        # Special handling for priority sorting
        if sort_field == "priority":
            # For priority, we might want custom ordering (High -> Medium -> Low)
            # This requires special handling after fetching
            order_by_clause = f"{sort_field} {sort_order}, modified desc"
        else:
            order_by_clause = f"{sort_field} {sort_order}"

        # Handle "My Todo" with special logic
        if type == "My Todo":
            # Fetch all potential todos with base filters
            all_todo_docs = frappe.get_all(
                "ToDo",
                fields=["name"],
                filters=filters,
                order_by=order_by_clause
            )

            # Filter for user's todos and apply search
            all_results = []
            search_lower = search.lower() if search else ""

            for doc in all_todo_docs:
                todo_doc = frappe.get_doc("ToDo", doc.name)
                todo_data = todo_doc.as_dict()

                # Check if this todo belongs to the user
                is_my_todo = (
                        todo_data.get("allocated_to") == user_email or
                        todo_data.get("allocated_to") == "" or
                        todo_data.get("allocated_to") is None or
                        todo_data.get("owner") == user
                )

                if not is_my_todo:
                    continue

                # Check if it matches search
                if search:
                    matches_search = (
                            search_lower in (todo_data.get("custom_subject", "") or "").lower() or
                            search_lower in (todo_data.get("description", "") or "").lower() or
                            search_lower in (todo_data.get("allocated_to", "") or "").lower()
                    )
                    if not matches_search:
                        continue

                # Add custom reminders if they exist
                if hasattr(todo_doc, "custom_reminders"):
                    todo_data["custom_reminders"] = [
                        c.as_dict() for c in (getattr(todo_doc, "custom_reminders", []) or [])
                    ]

                all_results.append(todo_data)

            total_count = len(all_results)
            result = all_results[limit_start:limit_start + limit_page_length]

        else:
            # For Team Todo, we can use more efficient database queries
            if search:
                # Add search as OR filters
                or_filters = [
                    ["ToDo","custom_subject", "like", f"%{search}%"],
                    ["ToDo","description", "like", f"%{search}%"],
                    ["ToDo","allocated_to", "like", f"%{search}%"]
                ]

                # Get count using get_all since we have or_filters
                count_result = frappe.get_all(
                    "ToDo",
                    fields=["name"],
                    filters=filters,
                    or_filters=or_filters,
                    pluck="name"
                )
                total_count = len(count_result)
            else:
                # Simple count when no search
                total_count = frappe.db.count("ToDo", filters=filters)

            # Get paginated records
            fields = ["name", "custom_subject", "description", "allocated_to",
                      "priority", "status", "date", "owner", "modified",
                      "custom_todo_type", "assigned_by"]
            todo_list = frappe.get_all(
                "ToDo",
                fields=fields,
                filters=filters,
                or_filters=or_filters if or_filters else None,
                order_by=order_by_clause,
                limit_start=limit_start,
                limit_page_length=limit_page_length
            )

            # Fetch full documents with child tables
            result = []
            for todo in todo_list:
                todo_doc = frappe.get_doc("ToDo", todo.name)
                todo_data = todo_doc.as_dict()

                # Add custom reminders if they exist
                if hasattr(todo_doc, "custom_reminders"):
                    todo_data["custom_reminders"] = [
                        c.as_dict() for c in (getattr(todo_doc, "custom_reminders", []) or [])
                    ]

                result.append(todo_data)
        # return filters
        # Calculate total pages
        total_pages = (total_count + page_size - 1) // page_size if page_size > 0 else 0

        return {
            "message": result,
            "total_pages": total_pages,
            "total_count": total_count,
            "current_page": int(page),
            "filters": filters,
            "or_filters": or_filters
        }

    except Exception as e:
        frappe.log_error(f"Error fetching ToDo records: {str(e)}", "get_todo_list_error")
        frappe.throw(_("Failed to fetch ToDo records. Check logs for details."))