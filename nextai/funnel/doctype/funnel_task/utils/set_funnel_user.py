import frappe
from nextai.funnel.doctype.funnel.funnel_user import (
    get_funnel_user_id, has_funnel_user as has_funnel_user_, is_handshake_done as is_handshake_done_, check as check_
)


def has_funnel_user():
    return has_funnel_user_()


def is_handshake_done():
    return is_handshake_done_()


def check():
    return check_()


def set_funnel_user():
    has_funnel_user = check()
    if not has_funnel_user:
        raise Exception("Funnel user not found")
    frappe.session.user = get_funnel_user_id()
