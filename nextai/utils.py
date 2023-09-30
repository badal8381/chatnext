import frappe


def create_response(type, message):
    return {
        "msg": type,
        "data": message
    }
