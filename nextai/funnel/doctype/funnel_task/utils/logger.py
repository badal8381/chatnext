import frappe

from nextai.funnel.doctype.funnel_task.utils.is_on_cloud import is_on_cloud

# frappe.utils.logger.set_log_level("DEBUG")


def info(*args):
    if is_on_cloud():
        frappe.logger("funnel").info(frappe.as_json(args))
    else:
        print(*args)


def debug(*args):
    if is_on_cloud():
        frappe.logger("funnel").debug(frappe.as_json(args))
    else:
        print(*args)


def warning(*args):
    if is_on_cloud():
        frappe.logger("funnel").warning(frappe.as_json(args))
    else:
        print(*args)


def error(*args):
    if is_on_cloud():
        frappe.logger("funnel").error(frappe.as_json(args))
    else:
        print(*args)
