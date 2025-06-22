import calendar
import json
from datetime import datetime, timedelta, time
from typing import List, Dict, Any, Optional

import frappe
from frappe import _
from frappe.auth import today
from frappe.database.database import getdate
from frappe.utils import get_time, relativedelta


class TodoRecurrenceManager:
    """Manages recurring ToDo creation with improved structure and error handling."""

    def __init__(self, parent_todo):
        self.parent_todo = parent_todo
        self.base_date = getdate(parent_todo.date)
        self.base_time = get_time(parent_todo.date)

    def create_recurring_todos(self) -> bool:
        """Main method to create recurring todos based on frequency."""
        if not self._should_create_recurring():
            return False

        try:
            todo_dates = self._calculate_todo_dates()
            if todo_dates:
                self._bulk_create_todos(todo_dates)
                return True
        except Exception as e:
            frappe.log_error(f"Error creating recurring todos: {str(e)}", "TodoRecurrence")
            return False

        return False

    def _should_create_recurring(self) -> bool:
        """Check if recurring todos should be created."""
        existing_todo = frappe.db.get_value("ToDo", {"custom_parent_todo": self.parent_todo.name}, ['name'])
        return not existing_todo and self.parent_todo.custom_event_set

    def _calculate_todo_dates(self) -> List[datetime]:
        """Calculate all dates for recurring todos based on frequency."""
        frequency_handlers = {
            "Day": self._calculate_daily_dates,
            "Week": self._calculate_weekly_dates,
            "Month": self._calculate_monthly_dates,
            "Year": self._calculate_yearly_dates
        }

        handler = frequency_handlers.get(self.parent_todo.custom_frequency)
        if not handler:
            return []

        return handler()

    def _calculate_daily_dates(self) -> List[datetime]:
        """Calculate dates for daily recurrence."""
        start_date = self.base_date + timedelta(days=self.parent_todo.custom_interval)
        end_date = self._get_end_date(start_date, days=365)

        dates = []
        current_date = start_date
        count = 0

        while self._should_continue(current_date, end_date, count):
            dates.append(current_date)
            current_date += timedelta(days=self.parent_todo.custom_interval)
            count += 1

        return dates

    def _calculate_weekly_dates(self) -> List[datetime]:
        """Calculate dates for weekly recurrence."""
        start_date = self.base_date + timedelta(weeks=self.parent_todo.custom_interval)
        end_date = self._get_end_date(start_date, weeks=52)

        days_map = {"Mon": 0, "Tue": 1, "Wed": 2, "Thu": 3, "Fri": 4, "Sat": 5, "Sun": 6}
        target_weekdays = [days_map[day.day] for day in self.parent_todo.custom_days]

        dates = []
        current_date = start_date
        count = 0

        while self._should_continue(current_date, end_date, count):
            week_dates = self._get_dates_for_weekdays(current_date, target_weekdays)
            dates.extend(week_dates)
            current_date += timedelta(weeks=self.parent_todo.custom_interval)
            count += 1

        return dates

    def _calculate_monthly_dates(self) -> List[datetime]:
        """Calculate dates for monthly recurrence."""
        start_date = self.base_date + relativedelta(months=self.parent_todo.custom_interval)
        end_date = self._get_end_date(start_date, days=365)

        weekday_map = {"mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6}
        target_weekdays = {weekday_map[day.day.lower()] for day in self.parent_todo.custom_days}

        dates = []
        current_date = start_date
        count = 0

        while self._should_continue(current_date, end_date, count):
            month_dates = self._get_month_dates_for_weekdays(current_date, target_weekdays)
            dates.extend(month_dates)
            current_date += relativedelta(months=self.parent_todo.custom_interval)
            count += 1

        return dates

    def _calculate_yearly_dates(self) -> List[datetime]:
        """Calculate dates for yearly recurrence."""
        start_date = self.base_date + relativedelta(years=self.parent_todo.custom_interval)
        end_date = self._get_end_date(start_date, days=3650)

        dates = []
        current_date = start_date
        count = 0

        while self._should_continue(current_date, end_date, count):
            dates.append(current_date)
            current_date += relativedelta(years=self.parent_todo.custom_interval)
            count += 1

        return dates

    def _get_end_date(self, start_date: datetime, **kwargs) -> Optional[datetime]:
        """Get end date based on custom_ends setting."""
        if self.parent_todo.custom_ends == "Never":
            return start_date + timedelta(**kwargs)
        elif self.parent_todo.custom_ends == "On":
            return getdate(self.parent_todo.custom_end_date)
        else:  # "After"
            return None  # Will use count-based logic

    def _should_continue(self, current_date: datetime, end_date: Optional[datetime], count: int) -> bool:
        """Check if we should continue creating todos."""
        if self.parent_todo.custom_ends == "After":
            return count < self.parent_todo.custom_occurences
        elif self.parent_todo.custom_ends == "On":
            return end_date and current_date <= end_date
        else:  # "Never"
            return end_date and current_date <= end_date

    def _get_dates_for_weekdays(self, base_date: datetime, target_weekdays: List[int]) -> List[datetime]:
        """Get dates for specific weekdays in a week."""
        dates = []
        for target_day in target_weekdays:
            delta_days = (target_day - base_date.weekday()) % 7
            date = base_date + timedelta(days=delta_days)
            dates.append(date)
        return dates

    def _get_month_dates_for_weekdays(self, base_date: datetime, target_weekdays: set) -> List[datetime]:
        """Get all dates in a month that fall on target weekdays."""
        year, month = base_date.year, base_date.month
        dates = []

        for day in range(1, calendar.monthrange(year, month)[1] + 1):
            if calendar.weekday(year, month, day) in target_weekdays:
                dates.append(datetime(year, month, day))

        return dates

    def _bulk_create_todos(self, todo_dates: List[datetime]) -> None:
        """Create multiple todos in a single transaction."""
        if not todo_dates:
            return

        reminders_data = self._prepare_reminders_data()

        docs_to_insert = []
        for todo_date in todo_dates:
            due_date = datetime.combine(todo_date, self.base_time)
            doc_data = self._prepare_todo_data(due_date, reminders_data)
            docs_to_insert.append(doc_data)

        # Bulk insert with single transaction
        try:
            for doc_data in docs_to_insert:
                doc = frappe.get_doc(doc_data)
                doc.insert(ignore_permissions=True)
            frappe.db.commit()
        except Exception as e:
            frappe.db.rollback()
            raise e

    def _prepare_reminders_data(self) -> List[Dict]:
        """Prepare reminders data for reuse."""
        return [{"unit": reminder.unit, "time": reminder.time}
                for reminder in self.parent_todo.custom_reminders]

    def _prepare_todo_data(self, due_date: datetime, reminders_data: List[Dict]) -> Dict[str, Any]:
        """Prepare todo document data."""
        return {
            "doctype": "ToDo",
            "description": self.parent_todo.description,
            "status": "Open",
            "priority": self.parent_todo.priority,
            "custom_todo_type": self.parent_todo.custom_todo_type,
            "custom_allocated_name": self.parent_todo.custom_allocated_name,
            "custom_subject": self.parent_todo.custom_subject,
            "allocated_to": self.parent_todo.allocated_to,
            "date": due_date,
            "custom_reminders": reminders_data,
            "custom_parent_todo": self.parent_todo.name,
            "custom_remainders": self.parent_todo.custom_remainders
        }

# Refactored main functions
def create_repeat_event(self, method):
    """Create recurring events using the improved TodoRecurrenceManager."""
    manager = TodoRecurrenceManager(self)
    success = manager.create_recurring_todos()

    if not success:
        frappe.log_error(f"Failed to create recurring todos for {self.name}", "TodoRecurrence")


def calculate_unit(self, method):
    """Calculate reminder units with improved error handling."""
    if not self.custom_remainders or not self.custom_reminders:
        return

    try:
        date_obj = datetime.strptime(str(self.date), "%Y-%m-%d %H:%M:%S")

        unit_multipliers = {
            "minutes": 1,
            "hours": 60,
            "days": 24 * 60
        }

        docs_to_create = []
        for reminder in self.custom_reminders:
            multiplier = unit_multipliers.get(reminder.unit, 1)
            unit_conversion = reminder.time * multiplier
            remainder_time = date_obj - timedelta(minutes=unit_conversion)

            doc_data = {
                "doctype": "ToDo Remainders",
                "todo": self.name,
                "remainder": unit_conversion,
                "remainder_time": remainder_time
            }
            docs_to_create.append(doc_data)

        # Bulk create reminders
        for doc_data in docs_to_create:
            doc = frappe.new_doc("ToDo Remainders")
            doc.update(doc_data)
            doc.save(ignore_permissions=True)

    except Exception as e:
        frappe.log_error(f"Error calculating reminders for {self.name}: {str(e)}", "TodoReminders")


@frappe.whitelist()
def get_todo_list(type=None, page=1, page_size=10, search=None, due_filter=None,
                  priority=None, todo_type_filter=None, allocated_to=None,
                  assigned_by=None, sort_by=None, sort_order="desc"):
    """
    Optimized version of get_todo_list with better error handling and performance.

    Args:
        type: The type of TODO records to fetch ("Team Todo" or "My Todo")
        page: Page number (default: 1)
        page_size: Records per page (default: 10)
        search: Search string for filtering
        due_filter: Due date filter ("Today", "Next 7 Days", etc.)
        priority: Priority filter ("Low", "Medium", "High")
        todo_type_filter: JSON string of todo types to filter
        allocated_to: User email or JSON array of emails
        assigned_by: User who assigned the todo
        sort_by: Field to sort by
        sort_order: Sort order ("asc" or "desc")
    """
    try:
        # Input validation and type conversion
        if not type:
            frappe.throw(_("Type parameter is required"))

        page = max(1, int(page or 1))
        page_size = max(1, min(100, int(page_size or 10)))  # Limit max page size
        sort_order = str(sort_order or "desc").lower()

        user = frappe.session.user
        user_email = frappe.db.get_value("User", user, "email")

        if not user_email:
            frappe.throw(_("User email not found"))

        # Get base query builder
        query_builder = TodoQueryBuilder(user, user_email, str(type))

        # Apply filters
        query_builder.apply_filters(
            search=search,
            due_filter=due_filter,
            priority=priority,
            todo_type_filter=todo_type_filter,
            allocated_to=allocated_to,
            assigned_by=assigned_by
        )

        # Get results with pagination
        results = query_builder.get_paginated_results(page, page_size, sort_by, sort_order)

        return results

    except Exception as e:
        frappe.log_error(f"Error in get_todo_list: {str(e)}", "TodoListError")
        return {
            "message": [],
            "total_pages": 0,
            "total_count": 0,
            "current_page": page,
            "error": "Failed to fetch todo list"
        }


# Utility functions (keeping from original code)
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
    try:
        # Check if cached
        cache_key = f"team_members_{user}"
        cached_result = frappe.cache().get_value(cache_key)

        if cached_result:
            return cached_result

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

        # Add manager to the list if exists
        if reports_to:
            manager_doc = frappe.get_all(
                "Employee",
                filters={"name": reports_to},
                fields=["user_id"]
            )
            if manager_doc and manager_doc[0].get("user_id"):
                user_list.append(manager_doc[0]["user_id"])

        # Add team members (people who report to the same manager)
        team_members = frappe.get_all(
            "Employee",
            filters={"reports_to": manager_name},
            fields=["user_id"]
        )
        user_list.extend([member["user_id"] for member in team_members if member.get("user_id")])

        result = list(set(user_list))

        # Cache for 5 minutes
        frappe.cache().set_value(cache_key, result, expires_in_sec=300)

        return result # Remove duplicates

    except Exception as e:
        frappe.log_error(f"Error getting team members for {user}: {str(e)}", "TeamMembersError")
        return []


class TodoQueryBuilder:
    """Helper class to build and execute todo queries efficiently."""

    def __init__(self, user: str, user_email: str, todo_type: str):
        self.user = user
        self.user_email = user_email
        self.todo_type = todo_type
        self.filters = []
        self.or_filters = []

        # Initialize base filters
        self._setup_base_filters()

    def _setup_base_filters(self):
        """Setup base filters for the query."""
        # Check if status field exists
        todo_meta = frappe.get_meta("ToDo")
        field_names = [df.fieldname for df in todo_meta.get("fields")]

        if "status" in field_names:
            self.filters.append(["ToDo", "status", "!=", "Closed"])

        # Apply type-specific filters
        if self.todo_type == "Team Todo":
            team_members = get_team_members(self.user) or []
            if team_members:
                self.filters.append(["ToDo", "allocated_to", "in", team_members])

    def apply_filters(self, **kwargs):
        """Apply various filters to the query."""
        self._apply_due_filter(kwargs.get('due_filter'))
        self._apply_priority_filter(kwargs.get('priority'))
        self._apply_search_filter(kwargs.get('search'))
        self._apply_allocated_to_filter(kwargs.get('allocated_to'))
        self._apply_assigned_by_filter(kwargs.get('assigned_by'))
        self._apply_todo_type_filter(kwargs.get('todo_type_filter'))

    def _apply_due_filter(self, due_filter: str):
        """Apply due date filter."""
        if not due_filter:
            return

        todo_meta = frappe.get_meta("ToDo")
        field_names = [df.fieldname for df in todo_meta.get("fields")]

        if "date" not in field_names:
            return

        today = datetime.today()
        today_start = datetime.combine(today, time.min)
        today_end = datetime.combine(today, time.max)
        next_7_days = frappe.utils.add_days(today, 7)
        next_30_days = frappe.utils.add_days(today, 30)

        due_filters = {
            "Today": [["ToDo", "date", ">=", today_start], ["ToDo", "date", "<=", today_end]],
            "Next 7 Days": [["ToDo", "date", ">=", today], ["ToDo", "date", "<=", next_7_days]],
            "Next 30 Days": [["ToDo", "date", ">=", today], ["ToDo", "date", "<=", next_30_days]],
            "Older": [["ToDo", "date", "<", today]],
            "Over 30 Days": [["ToDo", "date", ">", next_30_days]]
        }

        if due_filter in due_filters:
            self.filters.extend(due_filters[due_filter])

    def _apply_priority_filter(self, priority: str):
        """Apply priority filter."""
        if priority:
            self.filters.append(["ToDo", "priority", "=", priority])

    def _apply_search_filter(self, search: str):
        """Apply search filter."""
        if search:
            self.or_filters.extend([
                ["ToDo", "custom_subject", "like", f"%{search}%"],
                ["ToDo", "description", "like", f"%{search}%"],
                ["ToDo", "allocated_to", "like", f"%{search}%"]
            ])

    def _apply_allocated_to_filter(self, allocated_to: str):
        """Apply allocated_to filter."""
        if not allocated_to:
            return

        try:
            allocated_to_list = json.loads(allocated_to)
            if isinstance(allocated_to_list, list):
                if allocated_to_list:  # Only apply if list is not empty
                    self.filters.append(["ToDo", "allocated_to", "in", allocated_to_list])
            else:
                self.filters.append(["ToDo", "allocated_to", "=", allocated_to])
        except (json.JSONDecodeError, TypeError):
            self.filters.append(["ToDo", "allocated_to", "=", allocated_to])

    def _apply_assigned_by_filter(self, assigned_by: str):
        """Apply assigned_by filter."""
        if not assigned_by:
            return

        try:
            assigned_by_list = json.loads(assigned_by)
            if isinstance(assigned_by_list, list):
                if assigned_by_list:  # Only apply if list is not empty
                    self.filters.append(["ToDo", "assigned_by", "in", assigned_by_list])
            else:
                self.filters.append(["ToDo", "assigned_by", "=", assigned_by])
        except (json.JSONDecodeError, TypeError):
            self.filters.append(["ToDo", "assigned_by", "=", assigned_by])

    def _apply_todo_type_filter(self, todo_type_filter: str):
        """Apply todo type filter."""
        if not todo_type_filter:
            return

        try:
            todo_types = json.loads(todo_type_filter)
            if isinstance(todo_types, list) and todo_types:
                self.filters.append(["ToDo", "custom_todo_type", "in", todo_types])
        except json.JSONDecodeError:
            frappe.log_error(f"Invalid todo_type_filter JSON: {todo_type_filter}", "get_todo_list_error")

    def get_paginated_results(self, page: int, page_size: int, sort_by: str, sort_order: str):
        """Execute query and return paginated results."""
        # Calculate pagination
        limit_start = (page - 1) * page_size
        limit_page_length = page_size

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

        sort_field = valid_sort_fields.get(sort_by, "modified")
        if sort_order not in ["asc", "desc"]:
            sort_order = "desc"

        order_by_clause = f"{sort_field} {sort_order}"

        # Handle "My Todo" with special logic
        if self.todo_type == "My Todo":
            return self._handle_my_todo_query(limit_start, limit_page_length, order_by_clause)
        else:
            return self._handle_team_todo_query(limit_start, limit_page_length, order_by_clause, page_size)

    def _handle_my_todo_query(self, limit_start: int, limit_page_length: int, order_by_clause: str):
        """Handle My Todo query with special filtering logic."""
        # Fetch all potential todos with base filters
        all_todo_docs = frappe.get_all(
            "ToDo",
            fields=["name"],
            filters=self.filters,
            order_by=order_by_clause
        )

        # Filter for user's todos
        all_results = []
        for doc in all_todo_docs:
            todo_doc = frappe.get_doc("ToDo", doc.name)
            todo_data = todo_doc.as_dict()

            # Check if this todo belongs to the user
            is_my_todo = (
                    todo_data.get("allocated_to") == self.user_email
            )

            if not is_my_todo:
                continue

            # Add custom reminders if they exist
            if hasattr(todo_doc, "custom_reminders"):
                todo_data["custom_reminders"] = [
                    c.as_dict() for c in (getattr(todo_doc, "custom_reminders", []) or [])
                ]

            all_results.append(todo_data)

        total_count = len(all_results)
        result = all_results[limit_start:limit_start + limit_page_length]

        return self._format_response(result, total_count, limit_start // limit_page_length + 1, limit_page_length)

    def _handle_team_todo_query(self, limit_start: int, limit_page_length: int, order_by_clause: str, page_size: int):
        """Handle Team Todo query with efficient database operations."""
        # Get count
        if self.or_filters:
            count_result = frappe.get_all(
                "ToDo",
                fields=["name"],
                filters=self.filters,
                or_filters=self.or_filters,
                pluck="name"
            )
            total_count = len(count_result)
        else:
            total_count = frappe.db.count("ToDo", filters=self.filters)

        # Get paginated records
        fields = ["name", "custom_subject", "description", "allocated_to",
                  "priority", "status", "date", "owner", "modified",
                  "custom_todo_type", "assigned_by"]

        todo_list = frappe.get_all(
            "ToDo",
            fields=fields,
            filters=self.filters,
            or_filters=self.or_filters if self.or_filters else None,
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

        return self._format_response(result, total_count, limit_start // limit_page_length + 1, page_size)

    def _format_response(self, result: list, total_count: int, current_page: int, page_size: int):
        """Format the API response."""
        total_pages = (total_count + page_size - 1) // page_size if page_size > 0 else 0

        return {
            "message": result,
            "total_pages": total_pages,
            "total_count": total_count,
            "current_page": current_page,
            "filters": self.filters,
            "or_filters": self.or_filters
        }