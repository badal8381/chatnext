import frappe
from nextai.utils import send_authorized_core_request


# nextai.funnel.apis.funnel_integration_creds.is_funnel_admin
@frappe.whitelist()
def is_funnel_admin():
    user_id = frappe.session.user
    if user_id == "Administrator":
        return True

    roles = frappe.get_roles(user_id)

    if "Funnel Admin" in roles:
        return True

    return False


# nextai.funnel.apis.funnel_integration_creds.get_service_account_cred_list
@frappe.whitelist()
def get_service_account_cred_list():
    response = send_authorized_core_request(
        {},
        "GET",
        "chatnext_core.chatnext_core.doctype.customer_service_account_credential.customer_service_account_credential.get_service_account_credential_list",
    )

    return response.json().get("message")


# nextai.funnel.apis.funnel_integration_creds.add_update_service_account_cred
@frappe.whitelist()
def add_update_service_account_cred(
    integration_type, integration_name, credentials, name=None
):
    if not integration_type:
        raise ValueError("integration_type cannot be empty.")
    if not integration_name:
        raise ValueError("integration_name cannot be empty.")
    if not credentials:
        raise ValueError("credentials cannot be empty.")

    payload = {
        "integration_type": integration_type,
        "integration_name": integration_name,
        "credentials": credentials,
        "name": name,
    }

    response = send_authorized_core_request(
        payload,
        "POST",
        "chatnext_core.chatnext_core.doctype.customer_service_account_credential.customer_service_account_credential.add_update_service_account_credential",
    )
    return response.json().get("message")
