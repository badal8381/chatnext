import frappe


def get_fields(doc, fields: list[str]):
    obj = {}
    for field in fields:
        obj[field] = doc.get(field)
    return obj


@frappe.whitelist(methods=['GET'])
def get_boot_data():
    user_id = frappe.session.user
    user_doc = frappe.get_doc("User", user_id)
    user_fields = [
        'fullname', "time_zone", "email", "first_name", "first_name", "language", "user_type", "user_emails",
        "desk_theme", "last_active"
    ]
    micro_apps = frappe.get_all("CN Microapp", fields=["name", "content_route", "icon", "pinned", "title", "is_home"])
    return {
        "user_info": {
            "user_id": user_id,
            **get_fields(user_doc, user_fields),
            "roles": [role.role for role in user_doc.roles]
        },
        "micro_apps": micro_apps
    }
