import frappe
from frappe.utils import now_datetime
from nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message import WhatsAppMessage, send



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
            documents = frappe.get_all("WhatsApp Message", fields=['*'])

            for doc in documents:
                WhatsAppMessage(WhatsAppMessage.send)

        if task.get("type") == "Send Email":
            # TODO : go send email
            email = frappe.get_all("Email Account", fields=['email_id'])
            email_template = frappe.get_all("Email Template", fields=["*"])
            frappe.sendmail(recipients=email, message=email_template)
            

        if task.get("type") == "API Call":
            # TODO : API CALL
            pass 

    except Exception as e:
        print(e)

