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
        if parent_todo.date:
            self.base_date = getdate(parent_todo.date)
            # self.base_time = get_time(str(parent_todo.date))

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
            due_date = todo_date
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


def set_task_list(self, method):
    """
    Sync between string fields (custom_day_list, custom_reminders_list)
    and child table fields (custom_days, custom_reminders).

    Improved version with proper error handling and safer evaluation.
    """
    try:
        # Convert custom_day_list string to custom_days child table
        if self.custom_day_list and not self.custom_days:
            try:
                day_list = json.loads(self.custom_day_list) if isinstance(self.custom_day_list,
                                                                          str) else self.custom_day_list
                if isinstance(day_list, list):
                    for day in day_list:
                        self.append("custom_days", {"day": day})
            except (json.JSONDecodeError, TypeError) as e:
                frappe.log_error(f"Error parsing custom_day_list: {str(e)}", "SetTaskListError")

        # Convert custom_reminders_list string to custom_reminders child table
        if self.custom_reminders_list and not self.custom_reminders:
            try:
                reminders_list = json.loads(self.custom_reminders_list) if isinstance(self.custom_reminders_list,
                                                                                      str) else self.custom_reminders_list
                if isinstance(reminders_list, list):
                    for reminder in reminders_list:
                        if isinstance(reminder, dict) and "time" in reminder and "unit" in reminder:
                            self.append("custom_reminders", {
                                "time": reminder.get("time"),
                                "unit": reminder.get("unit")
                            })
            except (json.JSONDecodeError, TypeError) as e:
                frappe.log_error(f"Error parsing custom_reminders_list: {str(e)}", "SetTaskListError")

        # Sync child tables back to string fields
        if not self.custom_day_list and self.custom_days:
            day_list = [day.day for day in self.custom_days if day.day]
            self.custom_day_list = json.dumps(day_list)

        if not self.custom_reminders_list and self.custom_reminders:
            reminders_list = [
                {"time": reminder.time, "unit": reminder.unit}
                for reminder in self.custom_reminders
                if reminder.time and reminder.unit
            ]
            self.custom_reminders_list = json.dumps(reminders_list)

    except Exception as e:
        frappe.log_error(f"Error in set_task_list: {str(e)}", "SetTaskListError")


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
                  assigned_by=None, sort_by=None, sort_order="desc", status_filter=None, category_filter=None):
    """
    Heavily optimized version of get_todo_list with minimal database calls.
    """
    try:
        # Get parameters from different sources
        if not type and frappe.local.request:
            request_data = frappe.local.request.get_json() or {}
            type = request_data.get('type')
            page = request_data.get('page', page)
            page_size = request_data.get('page_size', page_size)
            search = request_data.get('search', search)
            due_filter = request_data.get('due_filter', due_filter)
            priority = request_data.get('priority', priority)
            todo_type_filter = request_data.get('todo_type_filter', todo_type_filter)
            allocated_to = request_data.get('allocated_to', allocated_to)
            assigned_by = request_data.get('assigned_by', assigned_by)
            sort_by = request_data.get('sort_by', sort_by)
            sort_order = request_data.get('sort_order', sort_order)
            status_filter = request_data.get('status_filter', status_filter)
            category_filter = request_data.get('category_filter', category_filter)
            
        # Input validation and type conversion
        if not type:
            return {
                "message": [],
                "total_pages": 0,
                "total_count": 0,
                "current_page": int(page) if page else 1,
                "error": "Type parameter is required"
            }

        page = max(1, int(page or 1))
        page_size = max(1, min(100, int(page_size or 10)))
        sort_order = str(sort_order or "desc").lower()

        user = frappe.session.user


        # Get optimized query builder
        query_builder = OptimizedTodoQueryBuilder(user, str(type))

        # Apply filters
        query_builder.apply_filters(
            search=search,
            due_filter=due_filter,
            priority=priority,
            todo_type_filter=todo_type_filter,
            allocated_to=allocated_to,
            assigned_by=assigned_by,
            status_filter=status_filter,
            category_filter=category_filter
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

@frappe.whitelist()
def get_team_members(user=None):
    """
    Optimized team members function with improved caching and single query.
    Now includes users who are assigned tasks by the current user (task owner).
    """
    try:
        # Default to session user if not provided
        if not user:
            user = frappe.session.user

        # Check cache first
        cache_key = f"direct_reports_{user}"
        cached_result = frappe.cache().get_value(cache_key)
        if cached_result:
            return cached_result

        user_list = []

        # Check if Employee table exists for hierarchy-based team members
        if frappe.db.has_table("Employee"):
            # Single query to get employee and manager info
            employee_data = frappe.db.sql("""
                SELECT e1.name, e1.reports_to, e2.user_id as manager_user_id
                FROM `tabEmployee` e1
                LEFT JOIN `tabEmployee` e2 ON e1.reports_to = e2.name
                WHERE e1.user_id = %s
            """, (user,), as_dict=True)

            if employee_data:
                employee = employee_data[0]

                # Add manager if exists
                if employee.get("manager_user_id"):
                    user_list.append(employee["manager_user_id"])

                # # Get peers - people who report to the same manager
                # if employee.get("reports_to"):
                #     peers = frappe.db.sql("""
                #         SELECT user_id
                #         FROM `tabEmployee`
                #         WHERE reports_to = %s
                #         AND user_id IS NOT NULL
                #         AND user_id != %s
                #     """, (employee["reports_to"], user), as_dict=True)

                #     user_list.extend([peer["user_id"] for peer in peers])

                # Get direct reports - people who report to current user
                direct_reports = frappe.db.sql("""
                    SELECT user_id
                    FROM `tabEmployee`
                    WHERE reports_to = %s
                    AND user_id IS NOT NULL
                """, (employee["name"],), as_dict=True)

                user_list.extend([report["user_id"] for report in direct_reports])

        result = list(set(user_list))  # Remove duplicates

        # Cache for 10 minutes
        frappe.cache().set_value(cache_key, result, expires_in_sec=600)

        return result

    except Exception as e:
        frappe.log_error(f"Error getting direct reports for {user}: {str(e)}", "DirectReportsError")
        return []

class OptimizedTodoQueryBuilder:
    """Heavily optimized query builder with minimal database calls."""

    def __init__(self, user: str, todo_type: str):
        self.user = user
        self.todo_type = todo_type
        self.filters = []
        self.or_filters = []
        # Initialize base filters
        self._setup_base_filters()

    def _setup_base_filters(self):
        """Setup base filters for the query."""
        # Check if status field exists (cached)
        if not hasattr(self, '_status_field_exists'):
            todo_meta = frappe.get_meta("ToDo")
            field_names = {df.fieldname for df in todo_meta.get("fields")}
            self._status_field_exists = "status" in field_names

        # if self._status_field_exists:
        #     self.filters.append(["ToDo", "status", "!=", "Closed"])

        # Apply type-specific filters at database level
        if self.todo_type == "My Todo":
            self.filters.append(["ToDo", "allocated_to", "=", self.user])
        elif self.todo_type == "Team Todo":
            team_members = get_team_members(self.user) or []
            # For Team Todo, show:
            # 1. Tasks allocated to team members (if any team members exist)
            # 2. Tasks where current user is the owner (creator) but NOT allocated to them
            # This ensures users can see tasks they created for others, but not their own assigned tasks

            # Exclude tasks assigned to current user (these appear in My Todo)
            self.filters.append(["ToDo", "allocated_to", "!=", self.user])

            if team_members:
                # Show tasks allocated to team members
                self.filters.append(["ToDo", "allocated_to", "in", team_members])
            else:
                # If no team members, only show tasks created by user (owner) but assigned to others
                self.filters.append(["ToDo", "owner", "=", self.user])

    def apply_filters(self, **kwargs):
        """Apply various filters to the query."""
        self._apply_due_filter(kwargs.get('due_filter'))
        self._apply_priority_filter(kwargs.get('priority'))
        self._apply_search_filter(kwargs.get('search'))
        self._apply_allocated_to_filter(kwargs.get('allocated_to'))
        self._apply_assigned_by_filter(kwargs.get('assigned_by'))
        self._apply_todo_type_filter(kwargs.get('todo_type_filter'))
        self._apply_status_filter(kwargs.get('status_filter'))
        self._apply_category_filter(kwargs.get('category_filter'))

    def _apply_due_filter(self, due_filter: str):
        """Apply due date filter."""
        if not due_filter:
            return

        # Cache field existence check
        if not hasattr(self, '_date_field_exists'):
            todo_meta = frappe.get_meta("ToDo")
            field_names = {df.fieldname for df in todo_meta.get("fields")}
            self._date_field_exists = "date" in field_names

        if not self._date_field_exists:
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
            search_term = f"%{search}%"
            self.or_filters.extend([
                ["ToDo", "custom_subject", "like", search_term],
                ["ToDo", "description", "like", search_term],
                ["ToDo", "allocated_to", "like", search_term]
            ])

    def _apply_allocated_to_filter(self, allocated_to: str):
        """Apply allocated_to filter."""
        if not allocated_to:
            return

        try:
            allocated_to_list = json.loads(allocated_to)
            if isinstance(allocated_to_list, list) and allocated_to_list:
                self.filters.append(["ToDo", "allocated_to", "in", allocated_to_list])
            elif not isinstance(allocated_to_list, list):
                self.filters.append(["ToDo", "allocated_to", "=", allocated_to])
        except (json.JSONDecodeError, TypeError):
            self.filters.append(["ToDo", "allocated_to", "=", allocated_to])

    def _apply_assigned_by_filter(self, assigned_by: str):
        """Apply assigned_by filter."""
        if not assigned_by:
            return

        try:
            assigned_by_list = json.loads(assigned_by)
            if isinstance(assigned_by_list, list) and assigned_by_list:
                self.filters.append(["ToDo", "assigned_by", "in", assigned_by_list])
            elif not isinstance(assigned_by_list, list):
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

    def _apply_status_filter(self, status_filter: str):
        """Apply status filter."""
        if not status_filter:
            return

        # Check if status field exists (cached)
        if not hasattr(self, '_status_field_exists'):
            todo_meta = frappe.get_meta("ToDo")
            field_names = {df.fieldname for df in todo_meta.get("fields")}
            self._status_field_exists = "status" in field_names

        if not self._status_field_exists:
            return

        try:
            # Handle both single status and multiple statuses
            if isinstance(status_filter, str):
                try:
                    status_list = json.loads(status_filter)
                    if isinstance(status_list, list) and status_list:
                        self.filters.append(["ToDo", "status", "in", status_list])
                    elif not isinstance(status_list, list):
                        self.filters.append(["ToDo", "status", "=", status_filter])
                except (json.JSONDecodeError, TypeError):
                    # If it's not JSON, treat it as a single status
                    self.filters.append(["ToDo", "status", "=", status_filter])
            elif isinstance(status_filter, list):
                # If it's already a list
                self.filters.append(["ToDo", "status", "in", status_filter])
        except Exception as e:
            frappe.log_error(f"Error applying status filter {status_filter}: {str(e)}", "StatusFilterError")

    def _apply_category_filter(self, category_filter: str):
        """Apply category filter based on custom_todo_type."""
        if not category_filter:
            return

        try:
            # Handle single category filter
            if category_filter == "Uncategorized":
                # Filter for tasks with no category or empty category
                # Use proper SQL NULL handling
                self.or_filters.extend([
                    ["ToDo", "custom_todo_type", "is", "null"],
                    ["ToDo", "custom_todo_type", "=", ""]
                ])
            else:
                # Filter for specific category
                self.filters.append(["ToDo", "custom_todo_type", "=", category_filter])
        except Exception as e:
            frappe.log_error(f"Error applying category filter {category_filter}: {str(e)}", "CategoryFilterError")

    def get_paginated_results(self, page: int, page_size: int, sort_by: str, sort_order: str):
        """Execute optimized query and return paginated results."""
        # Calculate pagination
        limit_start = (page - 1) * page_size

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
        if sort_field == "priority":
            sort_field = """FIELD(priority, 'High', 'Medium', 'Low') """ + sort_order
        else:
            sort_field = f"{sort_field} {sort_order}"
        order_by_clause = sort_field

        # Get count efficiently
        total_count = self._get_total_count()

        # Get main todo data
        todo_list = self._get_todo_data(limit_start, page_size, order_by_clause)

        # Bulk fetch reminders for all todos in single query
        reminder_data = self._bulk_fetch_reminders([todo['name'] for todo in todo_list])

        # Attach reminders to todos
        for todo in todo_list:
            todo['custom_reminders'] = reminder_data.get(todo['name'], [])

        return self._format_response(todo_list, total_count, page, page_size)

    def _get_total_count(self) -> int:
        """Get total count efficiently."""
        if self.or_filters:
            # For OR filters, we need to use get_all to count
            count_result = frappe.get_all(
                "ToDo",
                fields=["name"],
                filters=self.filters,
                or_filters=self.or_filters,
                pluck="name"
            )
            return len(count_result)
        else:
            # Use direct count for better performance
            return frappe.db.count("ToDo", filters=self.filters)

    def _get_todo_data(self, limit_start: int, page_size: int, order_by_clause: str) -> list:
        """Get main todo data efficiently."""
        fields = [
            "name", "custom_subject", "description", "allocated_to",
            "priority", "status", "date", "owner", "modified",
            "custom_todo_type", "assigned_by", "creation",
            "reference_type", "reference_name", "custom_due_datetime", "custom_doctype_actions",
            "custom_funnel_task", "custom_approval_type", "custom_open_chatnext_assistant_on_action", "_user_tags",
            # Always include is_delegated and delegated_from for delegation badge
            "is_delegated", "delegated_from"
        ]

        return frappe.get_all(
            "ToDo",
            fields=fields,
            filters=self.filters,
            or_filters=self.or_filters if self.or_filters else None,
            order_by=order_by_clause,
            limit_start=limit_start,
            limit_page_length=page_size
        )

    def _bulk_fetch_reminders(self, todo_names: list) -> dict:
        """Bulk fetch all reminders in a single query."""
        if not todo_names:
            return {}

        # Check if custom_reminders table exists
        reminder_data = {}
        try:
            # Get all reminders for these todos in one query
            reminders = frappe.get_all(
                "ToDo Reminders",  # Adjust table name as needed
                fields=["parent", "unit", "time", "name"],
                filters={"parent": ["in", todo_names]},
                order_by="idx"
            )

            # Group reminders by parent todo
            for reminder in reminders:
                parent = reminder.pop("parent")
                if parent not in reminder_data:
                    reminder_data[parent] = []
                reminder_data[parent].append(reminder)

        except Exception as e:
            # If reminders table doesn't exist or has different structure
            frappe.log_error(f"Error fetching reminders: {str(e)}", "RemindersFetch")

        return reminder_data

    def _format_response(self, result: list, total_count: int, current_page: int, page_size: int):
        """Format the API response."""
        total_pages = (total_count + page_size - 1) // page_size if page_size > 0 else 0

        return {
            "message": result,
            "total_pages": total_pages,
            "total_count": total_count,
            "current_page": current_page
        }

@frappe.whitelist()
def show_team_todos(user):
    # Show Team Todo tab only if:
    # 1. User has team members, OR
    # 2. User has created tasks (is owner of any tasks)

    # Check for team members
    team_members = get_team_members(user) or []
    if len(team_members) > 0:
        return True

    # Check if user has created any active tasks (is owner)
    # Only count Open or In Progress tasks, not Closed/Completed ones
    owner_task_count = frappe.db.count("ToDo", filters={
        "owner": user,
        "status": ["in", ["Open", "In Progress"]]
    })
    if owner_task_count > 0:
        return True

    # No team members and no owned tasks - hide Team Todo
    return False

@frappe.whitelist()
def get_todo_categories(type=None):
    """
    Get available categories with task counts for the current user.
    """
    try:
        # Get parameters from different sources
        type_param = type or frappe.form_dict.get('type')
        if not type_param and frappe.local.request:
            request_data = frappe.local.request.get_json() or {}
            type_param = request_data.get('type')
            
        # Input validation - simplified approach
        if not type_param:
            return {"message": []}
            
        type_param = str(type_param)
            
        user = frappe.session.user
        
        # Build base conditions for the SQL query
        conditions = []
        params = []
        
        # Apply type-specific filters (same logic as get_todo_list)
        if type_param == "My Todo":
            conditions.append("allocated_to = %s")
            params.append(user)
        elif type_param == "Team Todo":
            team_members = get_team_members(user) or []
            if team_members:
                # Match the same logic as in OptimizedTodoQueryBuilder
                # Show tasks where allocated_to is in team members
                placeholders = ", ".join(["%s"] * len(team_members))
                conditions.append(f"allocated_to IN ({placeholders})")
                params.extend(team_members)
            else:
                # No team members, return empty result
                return {"message": []}
        
        # Add status filter to exclude completed/closed tasks
        conditions.append("status NOT IN ('Closed', 'Completed', 'Cancelled')")

        # Build WHERE clause
        where_clause = ""
        if conditions:
            where_clause = "WHERE " + " AND ".join(conditions)

        # Execute query to get categories with counts (only open tasks)
        sql_query = f"""
            SELECT
                CASE
                    WHEN custom_todo_type IS NULL OR custom_todo_type = '' THEN 'Uncategorized'
                    ELSE custom_todo_type
                END as name,
                COUNT(*) as count
            FROM `tabToDo`
            {where_clause}
            GROUP BY
                CASE
                    WHEN custom_todo_type IS NULL OR custom_todo_type = '' THEN 'Uncategorized'
                    ELSE custom_todo_type
                END
            ORDER BY count DESC, name ASC
        """
        
        categories = frappe.db.sql(sql_query, params, as_dict=True)
        
        return {"message": categories}
        
    except Exception as e:
        frappe.log_error(f"Error in get_todo_categories: {str(e)}", "TodoCategoriesError")
        return {"message": []}