

import calendar
import frappe
from frappe import _
from frappe.auth import today
from frappe.database.database import getdate
from frappe.utils import get_time, relativedelta
from datetime import datetime, timedelta
from nextai.personal_whatsapp_integration.doctype.cn_pw_whatsapp_session.cn_pw_whatsapp_session import (
    check_is_system_manager,
)







def set_task_list(self,method):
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

    
        


def create_repeat_event(self,method):
    todo=frappe.db.get_value("ToDo",{"custom_parent_todo":self.name},['name'])
    if not todo:
        if self.custom_event_set:
            if self.custom_frequency=="Day":
                if self.custom_ends=="Never":
                    # Set the start date (2 days from today) and end date (1 year from today)
                    start_date = getdate(self.date) + timedelta(days=self.custom_interval)
                    end_date =getdate(self.date) + timedelta(days=365)
                    # Loop to create a ToDo every 2 days until the end date
                    while start_date <= end_date:
                        remainders=[]
                        for i in self.custom_reminders:
                            remainders.append({"unit":i.unit,"time":i.time})
                        due_date = datetime.combine(start_date, get_time(self.custom_due_datetime))
                        doc=frappe.get_doc({
                            "doctype": "ToDo",
                            "description": self.description,
                            "date": start_date,
                            "status": "Open",
                            "priority": self.priority,
                            "custom_todo_type": self.custom_todo_type,
                            "custom_allocated_name": self.custom_allocated_name,
                            "custom_subject":self.custom_subject,
                            "allocated_to":self.allocated_to,
                            "custom_due_datetime":due_date,
                            "custom_reminders":remainders,
                            "custom_parent_todo":self.name,
                            "custom_remainders":self.custom_remainders

                        })
                        doc.insert(ignore_permissions=True)
                        frappe.db.commit()
                        

                        # Increment the date by 2 days
                        start_date += timedelta(days=self.custom_interval)
                elif self.custom_ends=="On":
                    # Set the start date (2 days from today) and end date (1 year from today)
                    start_date = getdate(self.date) + timedelta(days=self.custom_interval)
                    end_date = self.custom_end_date
                    # Loop to create a ToDo every 2 days until the end date
                    while getdate(start_date) <= getdate(end_date):
                        due_date = datetime.combine(start_date, get_time(self.custom_due_datetime))

                        remainders=[]
                        for i in self.custom_reminders:
                            remainders.append({"unit":i.unit,"time":i.time})
                        doc=frappe.get_doc({
                            "doctype": "ToDo",
                            "description": self.description,
                            "date": start_date,
                            "status": "Open",
                            "priority": self.priority,
                            "custom_todo_type": self.custom_todo_type,
                            "custom_allocated_name": self.custom_allocated_name,
                            "custom_subject":self.custom_subject,
                            "allocated_to":self.allocated_to,
                            "custom_due_datetime":due_date,
                            "custom_reminders":remainders,
                            "custom_parent_todo":self.name,
                            "custom_remainders":self.custom_remainders

                        })
                        doc.insert(ignore_permissions=True)
                        frappe.db.commit()
                        

                        # Increment the date by 2 days
                        start_date += timedelta(days=self.custom_interval)
                elif self.custom_ends=="After":
                    # Set the start date (2 days from today)
                    start_date = getdate(self.date) + timedelta(days=self.custom_interval)

                    # Define the number of repetitions
                    repeat_count = self.custom_occurences

                    # Loop to create a ToDo every 2 days for 30 times
                    for i in range(repeat_count):
                        due_date = datetime.combine(start_date, get_time(self.custom_due_datetime))

                        remainders=[]
                        for i in self.custom_reminders:
                            remainders.append({"unit":i.unit,"time":i.time})
                        doc=frappe.get_doc({
                            "doctype": "ToDo",
                            "description": self.description,
                            "date": start_date,
                            "status": "Open",
                            "priority": self.priority,
                            "custom_todo_type": self.custom_todo_type,
                            "custom_allocated_name": self.custom_allocated_name,
                            "custom_subject":self.custom_subject,
                            "allocated_to":self.allocated_to,
                            "custom_due_datetime":due_date,
                            "custom_reminders":remainders,
                            "custom_parent_todo":self.name,
                            "custom_remainders":self.custom_remainders

                        })
                        doc.insert(ignore_permissions=True)
                        frappe.db.commit()
                        

                        # Increment the date by 2 days
                        start_date += timedelta(days=self.custom_interval)

            if self.custom_frequency=="Year":
                if self.custom_ends=="Never":
                    # Set the start date (2 days from today) and end date (1 year from today)
                    start_date = getdate(self.date) + relativedelta(years=self.custom_interval)
                    end_date = getdate(self.date) + timedelta(days=3650)

                    # Loop to create a ToDo every 2 days until the end date
                    while start_date <= end_date:
                        due_date = datetime.combine(start_date, get_time(self.custom_due_datetime))
                        remainders=[]
                        for i in self.custom_reminders:
                            remainders.append({"unit":i.unit,"time":i.time})
                        doc=frappe.get_doc({
                            "doctype": "ToDo",
                            "description": self.description,
                            "date": start_date,
                            "status": "Open",
                            "priority": self.priority,
                            "custom_todo_type": self.custom_todo_type,
                            "custom_allocated_name": self.custom_allocated_name,
                            "custom_subject":self.custom_subject,
                            "allocated_to":self.allocated_to,
                            "custom_due_datetime":due_date,
                            "custom_reminders":remainders,
                            "custom_parent_todo":self.name,
                            "custom_remainders":self.custom_remainders

                        })
                        doc.insert(ignore_permissions=True)
                        frappe.db.commit()
                        

                        # Increment the date by 2 days
                        start_date += relativedelta(years=self.custom_interval) 
                elif self.custom_ends=="After":
                    start_date = getdate(self.date) + relativedelta(years=self.custom_interval) 

                    # Define the number of repetitions
                    repeat_count = self.custom_occurences

                    # Loop to create a ToDo every 2 days for 30 times
                    for i in range(repeat_count):
                        due_date = datetime.combine(start_date, get_time(self.custom_due_datetime))
                        remainders=[]
                        for i in self.custom_reminders:
                            remainders.append({"unit":i.unit,"time":i.time})
                        doc=frappe.get_doc({
                            "doctype": "ToDo",
                            "description": self.description,
                            "date": start_date,
                            "status": "Open",
                            "priority": self.priority,
                            "custom_todo_type": self.custom_todo_type,
                            "custom_allocated_name": self.custom_allocated_name,
                            "custom_subject":self.custom_subject,
                            "allocated_to":self.allocated_to,
                            "custom_due_datetime":due_date,
                            "custom_reminders":remainders,
                            "custom_parent_todo":self.name,
                            "custom_remainders":self.custom_remainders

                        })
                        doc.insert(ignore_permissions=True)
                        frappe.db.commit()
                        

                        start_date += relativedelta(years=self.custom_interval) 

                    
                elif self.custom_ends=="On":
                    

                    start_date = getdate(self.date) + relativedelta(years=self.custom_interval)
                    end_date = getdate(self.custom_end_date)

                    while getdate(start_date) <= end_date:
                        due_date = datetime.combine(start_date, get_time(self.custom_due_datetime))
                        remainders=[]
                        for i in self.custom_reminders:
                            remainders.append({"unit":i.unit,"time":i.time})
                        doc=frappe.get_doc({
                            "doctype": "ToDo",
                            "description": self.description,
                            "date": start_date,
                            "status": "Open",
                            "priority": self.priority,
                            "custom_todo_type": self.custom_todo_type,
                            "custom_allocated_name": self.custom_allocated_name,
                            "custom_subject":self.custom_subject,
                            "allocated_to":self.allocated_to,
                            "custom_due_datetime":due_date,
                            "custom_reminders":remainders,
                            "custom_parent_todo":self.name,
                            "custom_remainders":self.custom_remainders

                        })
                        doc.insert(ignore_permissions=True)
                        frappe.db.commit()
                        

                        start_date += relativedelta(years=self.custom_interval)


            if self.custom_frequency=="Week":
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
                            due_date = datetime.combine(todo_date, get_time(self.custom_due_datetime))
                            remainders=[]
                            for i in self.custom_reminders:
                                remainders.append({"unit":i.unit,"time":i.time})
                            doc=frappe.get_doc({
                                "doctype": "ToDo",
                                "description": self.description,
                                "date": todo_date,
                                "status": "Open",
                                "priority": self.priority,
                                "custom_todo_type": self.custom_todo_type,
                                "custom_allocated_name": self.custom_allocated_name,
                                "custom_subject":self.custom_subject,
                                "allocated_to":self.allocated_to,
                                "custom_due_datetime":due_date,
                                "custom_reminders":remainders,
                                "custom_parent_todo":self.name,
                                "custom_remainders":self.custom_remainders

                            })
                            doc.insert(ignore_permissions=True)

                        current_date += timedelta(weeks=self.custom_interval)

                    frappe.db.commit()

                elif self.custom_ends=="After":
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
                            due_date = datetime.combine(todo_date, get_time(self.custom_due_datetime))
                            remainders=[]
                            for i in self.custom_reminders:
                                remainders.append({"unit":i.unit,"time":i.time})
                            doc=frappe.get_doc({
                                "doctype": "ToDo",
                                "description": self.description,
                                "date": todo_date,
                                "status": "Open",
                                "priority": self.priority,
                                "custom_todo_type": self.custom_todo_type,
                                "custom_allocated_name": self.custom_allocated_name,
                                "custom_subject":self.custom_subject,
                                "allocated_to":self.allocated_to,
                                "custom_due_datetime":due_date,
                                "custom_reminders":remainders,
                                "custom_parent_todo":self.name,
                                "custom_remainders":self.custom_remainders

                            })
                            doc.insert(ignore_permissions=True)

                        current_date += timedelta(weeks=self.custom_interval)

                    frappe.db.commit()
                elif self.custom_ends=="On":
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
                            due_date = datetime.combine(todo_date, get_time(self.custom_due_datetime))

                            remainders=[]
                            for i in self.custom_reminders:
                                remainders.append({"unit":i.unit,"time":i.time})
                            doc=frappe.get_doc({
                                "doctype": "ToDo",
                                "description": self.description,
                                "date": todo_date,
                                "status": "Open",
                                "priority": self.priority,
                                "custom_todo_type": self.custom_todo_type,
                                "custom_allocated_name": self.custom_allocated_name,
                                "custom_subject":self.custom_subject,
                                "allocated_to":self.allocated_to,
                                "custom_due_datetime":due_date,
                                "custom_reminders":remainders,
                                "custom_parent_todo":self.name,
                                "custom_remainders":self.custom_remainders

                            })
                            doc.insert(ignore_permissions=True)
                        current_date += timedelta(weeks=self.custom_interval)

                    frappe.db.commit()

            if self.custom_frequency=="Month":
                if self.custom_ends=="Never":
                    start_date = getdate(self.date)+ relativedelta(months=int(self.custom_interval))
                    end_date = self.date + timedelta(days=365)  # 1 year

                    weekday_map = {"mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6}

                    current_date = start_date
                
                    while current_date <= end_date:
                        todo_dates = []

                        target_days = {weekday_map[(day.day).lower()] for day in self.custom_days}

                        # Generate dates
                        result_dates = [
                            f"{getdate(current_date).year}-{getdate(current_date).month:02d}-{day:02d}"
                            for day in range(1, calendar.monthrange(getdate(current_date).year, getdate(current_date).month)[1] + 1)
                            if calendar.weekday(getdate(current_date).year, getdate(current_date).month, day) in target_days
                        ]



                        for todo_date in result_dates:
                            due_date = datetime.combine(todo_date, get_time(self.custom_due_datetime))
                            remainders=[]
                            for i in self.custom_reminders:
                                remainders.append({"unit":i.unit,"time":i.time})
                            doc=frappe.get_doc({
                                "doctype": "ToDo",
                                "description": self.description,
                                "date": todo_date,
                                "status": "Open",
                                "priority": self.priority,
                                "custom_todo_type": self.custom_todo_type,
                                "custom_allocated_name": self.custom_allocated_name,
                                "custom_subject":self.custom_subject,
                                "allocated_to":self.allocated_to,
                                "custom_due_datetime":due_date,
                                "custom_reminders":remainders,
                                "custom_parent_todo":self.name,
                                "custom_remainders":self.custom_remainders

                            })
                            doc.insert(ignore_permissions=True)

                        current_date += timedelta(months=self.custom_interval)

                    frappe.db.commit()
                elif self.custom_ends=="After":
                    start_date = self.date
        
                    for i in range(self.custom_occurences):
                        

                        target_days = {weekday_map[(day.day).lower()] for day in self.custom_days}

                        # Generate dates
                        result_dates = [
                            f"{getdate(current_date).year}-{getdate(current_date).month:02d}-{day:02d}"
                            for day in range(1, calendar.monthrange(getdate(current_date).year, getdate(current_date).month)[1] + 1)
                            if calendar.weekday(getdate(current_date).year, getdate(current_date).month, day) in target_days
                        ]



                        for todo_date in result_dates:
                            due_date = datetime.combine(todo_date, get_time(self.custom_due_datetime))
                            remainders=[]
                            for i in self.custom_reminders:
                                remainders.append({"unit":i.unit,"time":i.time})
                            doc=frappe.get_doc({
                                "doctype": "ToDo",
                                "description": self.description,
                                "date": todo_date,
                                "status": "Open",
                                "priority": self.priority,
                                "custom_todo_type": self.custom_todo_type,
                                "custom_allocated_name": self.custom_allocated_name,
                                "custom_subject":self.custom_subject,
                                "allocated_to":self.allocated_to,
                                "custom_due_datetime":due_date,
                                "custom_reminders":remainders,
                                "custom_parent_todo":self.name,
                                "custom_remainders":self.custom_remainders

                            })
                            doc.insert(ignore_permissions=True)

                        current_date += relativedelta(months=self.custom_interval)

                    frappe.db.commit()
                elif self.custom_ends=="On":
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
                            for day in range(1, calendar.monthrange(getdate(current_date).year, getdate(current_date).month)[1] + 1)
                            if calendar.weekday(getdate(current_date).year, getdate(current_date).month, day) in target_days
                        ]



                        for todo_date in result_dates:
                            due_date = datetime.combine(todo_date, get_time(self.custom_due_datetime))
                            if getdate(todo_date)< getdate(end_date):
                                remainders=[]
                                for i in self.custom_reminders:
                                    remainders.append({"unit":i.unit,"time":i.time})
                                doc=frappe.get_doc({
                                    "doctype": "ToDo",
                                    "description": self.description,
                                    "date": todo_date,
                                    "status": "Open",
                                    "priority": self.priority,
                                    "custom_todo_type": self.custom_todo_type,
                                    "custom_allocated_name": self.custom_allocated_name,
                                    "custom_subject":self.custom_subject,
                                    "allocated_to":self.allocated_to,
                                    "custom_due_datetime":due_date,
                                    "custom_reminders":remainders,
                                    "custom_parent_todo":self.name,
                                    "custom_remainders":self.custom_remainders

                                })
                            


                                doc.insert(ignore_permissions=True)

                        current_date += relativedelta(months=self.custom_interval)

                    frappe.db.commit()


def calculate_unit(self,method):
    if self.custom_remainders:

        for i in self.custom_reminders:
            doc=frappe.new_doc("ToDo Remainders")
            date_obj = datetime.strptime(str(self.custom_due_datetime), "%Y-%m-%d %H:%M:%S")

            doc.todo=self.name
            if i.unit=="hours":
                i.unit_conversion=i.time *60
                doc.remainder=i.unit_conversion
                
                doc.remainder_time=date_obj-timedelta(minutes=i.unit_conversion)
            if i.unit=="days":
                i.unit_conversion=i.time*24*60
                doc.remainder=i.unit_conversion
                doc.remainder_time=date_obj-timedelta(minutes=i.unit_conversion)
            if i.unit=="minutes":
                i.unit_conversion=i.time
                doc.remainder=i.unit_conversion
                doc.remainder_time=date_obj-timedelta(minutes=i.unit_conversion)
            doc.save(ignore_permissions=True)


def get_team_members(user):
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
def get_todo_list(type: str, page: int = 1, page_size: int = 10, search: str = None, due_filter: str = None,priority:str = None):
    try:
        user = frappe.session.user
        user_email = frappe.db.get_value("User", user, "email")
        team_members = get_team_members(user) or []
        filters, or_filters = [], []

        if type == "Team Todo":
            if not team_members:
                return {"message": [], "total_pages": 0}
            filters.append(["allocated_to", "in", team_members])

        elif type == "My Todo":
            or_filters.append(["allocated_to", "=", user_email])
            or_filters.append(["owner", "=", user])

        todo_meta = frappe.get_meta("ToDo")
        field_names = [df.fieldname for df in todo_meta.get("fields")]


        if "custom_due_datetime" in field_names and due_filter:
            today = frappe.utils.today()
            next_7_days = frappe.utils.add_days(today, 7)
            next_30_days = frappe.utils.add_days(today, 30)

            due_filters = {
                "Today": ["custom_due_datetime", "=", today],
                "Next 7 Days": ["custom_due_datetime", "between", [today, next_7_days]],
                "Next 30 Days": ["custom_due_datetime", "between", [today, next_30_days]],
                "Older": ["custom_due_datetime", "<", today],
                "Over 30 Days": ["custom_due_datetime", ">", next_30_days]
            }

            if due_filter in due_filters:
                filters.append(due_filters[due_filter])
            if(priority):
                filters.append(["priority", "=", priority])

        limit_start = 0
        limit_page_length = int(page) * int(page_size)

        todo_docs = frappe.get_all(
            "ToDo",
            fields=["name"],
            filters=filters,
            or_filters=or_filters,
            limit_start=limit_start,
            limit_page_length=limit_page_length,
            order_by="creation DESC"
        )

        total_count = frappe.db.count("ToDo", filters=filters, cache=False)

        result = []
        for doc in todo_docs:
            todo_doc = frappe.get_doc("ToDo", doc.name)
            todo_data = todo_doc.as_dict()
            todo_data["custom_reminders"] = [
                c.as_dict() for c in getattr(todo_doc, "custom_reminders", []) or []
            ]
            result.append(todo_data)

        if search:
            search = search.lower()
            result = [
                todo for todo in result if
                search in (todo.get("custom_subject", "") or "").lower() or
                search in (todo.get("description", "") or "").lower() or
                search in (todo.get("allocated_to","") or "").lower()
            ]
        if type == "My Todo":
            result = [
                todo for todo in result if todo.get("allocated_to") == user_email or todo.get("allocated_to") == ""
            ]
        return {
            "message": result,
            "total_pages": (total_count // page_size) + (1 if total_count % page_size > 0 else 0)
        }

    except Exception as e:
        frappe.log_error(f"Error fetching ToDo records: {str(e)}", "get_all_todo_with_all_fields")
        frappe.throw(_("Failed to fetch ToDo records. Check logs for details."))

