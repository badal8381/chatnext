

import frappe
from frappe.auth import today
from frappe.database.database import getdate
from frappe.utils import relativedelta
from datetime import datetime, timedelta







def set_task_list(self,method):
    if self.custom_day_list:
        for i in eval(self.custom_day_list):
            self.append("custom_days",{
                "day":i
            })
    if self.custom_reminders_list:
        for i in eval(self.custom_reminders_list):
            self.append("custom_reminders",{
                "time":i.get("time"),
                "unit":i.get("unit")
            })

    if not self.custom_day_list:
        day=[]
        for i in self.custom_days:
            day.append(i.day)
        self.custom_day_list=str(day)
    if not self.custom_reminders_list:
        remind=[]
        for i in self.custom_reminders:
            remind.append({"time":i.time,"unit":i.unit})
        self.custom_reminders_list=str(remind)

    
        



def create_repeat_event(self,method):
    if self.custom_event_set:
        if self.custom_frequency=="Day":
            if self.custom_ends=="Never":
                import frappe
                from datetime import datetime, timedelta

                # Set the start date (2 days from today) and end date (1 year from today)
                start_date = datetime.today() + timedelta(days=self.custom_interval)
                end_date = datetime.today() + timedelta(days=365)

                # Loop to create a ToDo every 2 days until the end date
                while start_date <= end_date:
                    todo = frappe.get_doc({
                        "doctype": "ToDo",
                        "description": self.description,
                        "date": start_date,
                        "status": "Open",
                        "priority": self.priority,
                        "custom_todo_type":self.custom_todo_type,
                        "custom_allocated_name":self.custom_allocated_name,
                        "custom_subject":self.custom_subject,
                    })
                    
                    todo.insert()
                    frappe.db.commit()
                    
                    print(f"ToDo created for {start_date.strftime('%Y-%m-%d')}")

                    # Increment the date by 2 days
                    start_date += timedelta(days=self.custom_interval)
            elif self.custom_ends=="On":
                import frappe
                from datetime import datetime, timedelta

                # Set the start date (2 days from today) and end date (1 year from today)
                start_date = datetime.today() + timedelta(days=self.custom_interval)
                days=getdate(self.custom_end_date)-getdate(today())
                print("$$$$$$$$$$$$$$$$",days)
                end_date = datetime.today() + timedelta(days=days.days)

                # Loop to create a ToDo every 2 days until the end date
                while start_date <= end_date:
                    todo = frappe.get_doc({
                        "doctype": "ToDo",
                        "description": self.description,
                        "date": start_date,
                        "status": "Open",
                        "priority": self.priority,
                        "custom_todo_type":self.custom_todo_type,
                        "custom_allocated_name":self.custom_allocated_name,
                         "custom_subject":self.custom_subject,
                    })
                    
                    todo.insert()
                    frappe.db.commit()
                    
                    print(f"ToDo created for {start_date.strftime('%Y-%m-%d')}")

                    # Increment the date by 2 days
                    start_date += timedelta(days=self.custom_interval)
            elif self.custom_ends=="After":
                import frappe
                from datetime import datetime, timedelta

                # Set the start date (2 days from today)
                start_date = datetime.today() + timedelta(days=self.custom_interval)

                # Define the number of repetitions
                repeat_count = self.custom_occurences

                # Loop to create a ToDo every 2 days for 30 times
                for i in range(repeat_count):
                    todo = frappe.get_doc({
                        "doctype": "ToDo",
                        "description": self.description,
                        "date": start_date,
                        "status": "Open",
                        "priority": self.priority,
                        "custom_todo_type":self.custom_todo_type,
                        "custom_allocated_name":self.custom_allocated_name,
                         "custom_subject":self.custom_subject,
                    })
                    
                    
                    todo.insert()
                    frappe.db.commit()
                    
                    print(f"ToDo {i+1} created for {start_date.strftime('%Y-%m-%d')}")

                    # Increment the date by 2 days
                    start_date += timedelta(days=self.custom_interval)

        if self.custom_frequency=="Week":
            if self.custom_ends=="Never":
                """Creates ToDo tasks every 2 weeks on Sat and Sun for 1 year"""
                start_date = datetime.today()
                end_date = start_date + timedelta(weeks=52)  # 1 year

                current_date = start_date

                while current_date <= end_date:
                    if current_date.weekday() in [5, 6]:  # 5 = Saturday, 6 = Sunday
                        frappe.get_doc({
                        "doctype": "ToDo",
                        "description": self.description,
                        "date": start_date,
                        "status": "Open",
                        "priority": self.priority,
                        "custom_todo_type":self.custom_todo_type,
                        "custom_allocated_name":self.custom_allocated_name
                    }).insert(ignore_permissions=True)

                    current_date += timedelta(days=1)  # Move to the next day

                frappe.db.commit() 
            elif self.custom_ends=="After":
                import frappe
                from datetime import datetime, timedelta

                # Set the start date (2 days from today) and end date (1 year from today)
                start_date = datetime.today() + timedelta(days=self.custom_interval)
                end_date = datetime.today() + timedelta(days=365)

                # Loop to create a ToDo every 2 days until the end date
                while start_date <= end_date:
                    todo = frappe.get_doc({
                        "doctype": "ToDo",
                        "description": self.description,
                        "date": start_date,
                        "status": "Open",
                        "priority": self.priority,
                        "custom_todo_type":self.custom_todo_type,
                        "custom_allocated_name":self.custom_allocated_name
                    })
                    
                    
                    todo.insert()
                    frappe.db.commit()
                    
                    print(f"ToDo created for {start_date.strftime('%Y-%m-%d')}")

                    # Increment the date by 2 days
                    start_date += timedelta(days=2)
            elif self.custom_ends=="On":
                import frappe
                from datetime import datetime, timedelta

                # Set the start date (2 days from today) and end date (1 year from today)
                start_date = datetime.today() + timedelta(days=self.custom_interval)
                end_date = datetime.today() + timedelta(days=365)

                # Loop to create a ToDo every 2 days until the end date
                while start_date <= end_date:
                    todo = frappe.get_doc({
                        "doctype": "ToDo",
                        "description": self.description,
                        "date": start_date,
                        "status": "Open",
                        "priority": self.priority,
                        "custom_todo_type":self.custom_todo_type,
                        "custom_allocated_name":self.custom_allocated_name
                    })
                    
                    
                    todo.insert()
                    frappe.db.commit()
                    
                    print(f"ToDo created for {start_date.strftime('%Y-%m-%d')}")

                    # Increment the date by 2 days
                    start_date += timedelta(days=2)

        if self.custom_frequency=="Year":
            if self.custom_ends=="Never":
                import frappe
                from datetime import datetime, timedelta

                # Set the start date (2 days from today) and end date (1 year from today)
                start_date = datetime.today() + relativedelta(years=self.custom_interval)
                end_date = datetime.today() + timedelta(days=3650)

                # Loop to create a ToDo every 2 days until the end date
                while start_date <= end_date:
                    todo = frappe.get_doc({
                        "doctype": "ToDo",
                        "description": self.description,
                        "date": start_date,
                        "status": "Open",
                        "priority": self.priority,
                        "custom_todo_type":self.custom_todo_type,
                        "custom_allocated_name":self.custom_allocated_name
                    })
                    
                    todo.insert()
                    frappe.db.commit()
                    
                    print(f"ToDo created for {start_date.strftime('%Y-%m-%d')}")

                    # Increment the date by 2 days
                    start_date += relativedelta(years=self.custom_interval) 
            elif self.custom_ends=="After":
                start_date = datetime.today() + relativedelta(years=self.custom_interval) 

                # Define the number of repetitions
                repeat_count = self.custom_occurences

                # Loop to create a ToDo every 2 days for 30 times
                for i in range(repeat_count):
                    todo = frappe.get_doc({
                        "doctype": "ToDo",
                        "description": self.description,
                        "date": start_date,
                        "status": "Open",
                        "priority": self.priority,
                        "custom_todo_type":self.custom_todo_type,
                        "custom_allocated_name":self.custom_allocated_name
                    })
                    
                    
                    todo.insert()
                    frappe.db.commit()
                    
                    print(f"ToDo {i+1} created for {start_date.strftime('%Y-%m-%d')}")

                    start_date += relativedelta(years=self.custom_interval) 

                   
            elif self.custom_ends=="On":
                

                start_date = datetime.today() + relativedelta(years=self.custom_interval)
                days=getdate(self.custom_end_date)-getdate(today())
                end_date = datetime.today() + timedelta(days=days.day)

                while start_date <= end_date:
                    todo = frappe.get_doc({
                        "doctype": "ToDo",
                        "description": self.description,
                        "date": start_date,
                        "status": "Open",
                        "priority": self.priority,
                        "custom_todo_type":self.custom_todo_type,
                        "custom_allocated_name":self.custom_allocated_name
                    })
                    
                    todo.insert()
                    frappe.db.commit()
                    

                    start_date += relativedelta(years=self.custom_interval)

        if self.custom_frequency=="Month":
            if self.custom_ends=="Never":
                """Creates ToDo tasks every 2 weeks on Sat and Sun for 1 year"""
                start_date = datetime.today()+relativedelta(months=self.custom_interval)
                end_date = start_date + timedelta(weeks=52)  # 1 year

                current_date = start_date

                while current_date <= end_date:
                    if current_date.weekday() in [5, 6]:  # 5 = Saturday, 6 = Sunday
                        frappe.get_doc({
                        "doctype": "ToDo",
                        "description": self.description,
                        "date": start_date,
                        "status": "Open",
                        "priority": self.priority,
                        "custom_todo_type":self.custom_todo_type,
                        "custom_allocated_name":self.custom_allocated_name
                    }).insert(ignore_permissions=True)

                    current_date += timedelta(days=1)  # Move to the next day

                frappe.db.commit() 
            elif self.custom_ends=="After":
                start_date = datetime.today()
    
                # Generate ToDos for the next 2 years (12 occurrences)
                for i in range(self.custom_occurences):
                    next_todo_date = get_next_saturday_or_sunday(start_date + relativedelta(months=2 * i))

                    frappe.get_doc({
                        "doctype": "ToDo",
                        "description": self.description,
                        "date": start_date,
                        "status": "Open",
                        "priority": self.priority,
                        "custom_todo_type":self.custom_todo_type,
                        "custom_allocated_name":self.custom_allocated_name
                    }).insert(ignore_permissions=True)
                    todo.insert()
                
                frappe.db.commit()
            elif self.custom_ends=="On":
                import frappe
                from datetime import datetime, timedelta

                # Set the start date (2 days from today) and end date (1 year from today)
                start_date = datetime.today() + timedelta(days=self.custom_interval)
                end_date = datetime.today() + timedelta(days=365)

                # Loop to create a ToDo every 2 days until the end date
                while start_date <= end_date:
                    todo = frappe.get_doc({
                        "doctype": "ToDo",
                        "description": self.description,
                        "date": start_date,
                        "status": "Open",
                        "priority": self.priority,
                        "custom_todo_type":self.custom_todo_type,
                        "custom_allocated_name":self.custom_allocated_name
                    })
                    
                    
                    todo.insert()
                    frappe.db.commit()
                    
                    print(f"ToDo created for {start_date.strftime('%Y-%m-%d')}")

                    # Increment the date by 2 days
                    start_date += timedelta(days=2)



def get_next_saturday_or_sunday(date):
    """Finds the next available Saturday or Sunday from a given date."""
    while date.weekday() not in [5, 6]:  # 5 = Saturday, 6 = Sunday
        date += timedelta(days=1)
    return date.date()
   