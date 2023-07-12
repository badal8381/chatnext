import frappe
from frappe.utils import now_datetime

def cron_job():
    current_datetime = now_datetime()
    tasks = frappe.get_all(
        'Automation Task',
        filters={'status': 'Pending', 'start': ['<', current_datetime]},
        fields=['*']
    )

    for task in tasks:
        frappe.enqueue('nextai.my_cron.start_task', task=task)

def start_task(task):
    try:
        if task.get("type") == "Send WhatsApp":
            # TODO : go send whatsapp
            pass

        if task.get("type") == "Send Email":
            # TODO : go send email
            pass 

        if task.get("type") == "API Call":
            # TODO : API CALL
            pass 

    except Exception as e:
        print(e)

