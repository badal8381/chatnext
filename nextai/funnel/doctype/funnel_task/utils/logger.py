import frappe

from nextai.funnel.doctype.funnel_task.utils.is_on_dev import is_on_dev


def info(*args):
    if is_on_dev():
        print(*args)
    else:
        frappe.logger("funnel").info(frappe.as_json(args))


def debug(*args):
    if is_on_dev():
        print(*args)
    else:
        frappe.logger("funnel").debug(frappe.as_json(args))


def warning(*args):
    if is_on_dev():
        print(*args)
    else:
        frappe.logger("funnel").warning(frappe.as_json(args))


def error(*args):
    if is_on_dev():
        print(*args)
    else:
        frappe.logger("funnel").error(frappe.as_json(args))
