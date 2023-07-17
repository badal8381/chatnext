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
        frappe.enqueue('nextai.cron.start_task', task=task)

def start_task(task):
    try:
        if task.get("type") == "Send WhatsApp":
            # TODO : go send whatsapp
            pass

        if task.get("type") == "Send Email":
            # TODO : go send email
            recipient = frappe.db.get_value("Email Account", {"name": task.get('email_account')}, 'email_id')
            subject = frappe.db.get_value("Email Template", {"name": task.get('email_template')}, 'subject')
            message = frappe.db.get_value("Email Template", {"name": task.get('email_template')}, 'response')
            context = task.get('email_payload')

            frappe.sendmail(recipients=recipient, subject=frappe.render_template(subject, context=context), message=frappe.render_template(message, context=context))     

            

        if task.get("type") == "API Call":
            # TODO : API CALL
            pass 

    except Exception as e:
        print(e)

