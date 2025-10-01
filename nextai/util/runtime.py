def safe_flag(name):
    try:
        import frappe

        return getattr(frappe.flags, name, False)
    except RuntimeError:
        return False


def get_frappe_runtime_context():
    try:
        import sys
        import frappe

        if safe_flag("in_install"):
            return "install"
        if safe_flag("in_migrate"):
            return "migrate"
        if safe_flag("in_patch"):
            return "patch"
        if safe_flag("in_scheduler"):
            return "scheduler"
        if safe_flag("in_test"):
            return "test"

        # API / web request
        try:
            if getattr(frappe.local, "request", None):
                return "api"
        except RuntimeError:
            pass

        # Interactive console
        if hasattr(sys, "ps1"):
            return "console"

        # If nothing bound → still booting
        try:
            _ = frappe.local.site
        except Exception:
            return "startup"

        # Default background worker / CLI
        return "job"
    except:
        return "unknown"
