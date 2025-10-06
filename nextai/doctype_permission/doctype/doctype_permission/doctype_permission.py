# Copyright (c) 2025, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils.safe_exec import safe_exec


class DocTypePermission(Document):

    def calculate_link_fields_with_write(self):
        meta_data = frappe.get_meta(self.ref_doctype)
        fields = meta_data.get("fields") or []
        all_link_fields = [f.get("fieldname") for f in fields if f.get("fieldtype") == "Link"]
        write_permitted_link_fields = [f for f in self.field_permissions if f.get("write") and f.get("field") in all_link_fields]

        def get_field_options(field_name):
            target_field = [f for f in fields if f.get("fieldname") == field_name]
            if not target_field:
                return None
            return target_field[0].get("options")

        self.selectable_doctypes = []
        self.extend(
            'selectable_doctypes',
            [{"ref_doctype": get_field_options(f.get("field")), "role": f.get("role")} for f in write_permitted_link_fields]
        )

    def before_update_after_submit(self):
        self.calculate_link_fields_with_write()

    def before_save(self):
        self.calculate_link_fields_with_write()

    def validate(self):
        if self.docstatus in (1, 2):
            self.testing = 0

    def clear_cache(self):
        frappe.cache.delete_value("doctype_permission_map")
        frappe.cache.delete_value("nextai_custom_permission_managed_doctypes")
        frappe.cache.delete_keys(f"custom_permission_meta:{self.ref_doctype}")
        frappe.cache.delete_keys(f"custom_permission_and_conditions:{self.ref_doctype}")
        frappe.cache.delete_keys(f"custom_field_permissions_for_list:{self.ref_doctype}")
        frappe.cache.delete_value(f"doctype_meta::{self.ref_doctype}")
        frappe.cache.hdel("doctype_meta", self.ref_doctype)
        for selectable_doctype in self.selectable_doctypes:
            frappe.cache.delete_value(f"doctype_meta::{selectable_doctype.ref_doctype}")
            frappe.cache.hdel("doctype_meta", selectable_doctype.ref_doctype)
        previous_doc = self.get_doc_before_save()
        if previous_doc:
            for selectable_doctype in previous_doc.selectable_doctypes:
                frappe.cache.delete_value(f"doctype_meta::{selectable_doctype.ref_doctype}")
        return super().clear_cache()

    def on_trash(self):
        self.clear_cache()

    def get_doctype_permission_conditions(self, user: str, script: str) -> list[str] | str | None:
        locals = {"user": user, "conditions": ""}
        safe_exec(script, None, locals, script_filename=self.name)
        if locals["conditions"]:
            return locals["conditions"]
        return None
