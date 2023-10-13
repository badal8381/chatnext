from frappe.sessions import Session
import frappe


def create_response(type, message):
    return {
        "msg": type,
        "data": message
    }




@frappe.whitelist()
def create_session(user):
    try:
        user = frappe.get_doc("User", user)
        settings = frappe.get_doc("ChatNext Settings")
        print()
        # frappe.logger("session").debug("ghjgjhmg")
        session = Session(
            user=user.name,
            resume=False,
            full_name=user.full_name,
            user_type=user.user_type,
        )
        return settings.deeplink_url + "/login?login=" + session.sid
    except Exception as e:
        frappe.logger("session").exception(e)
