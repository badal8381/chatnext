# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt
import frappe
from frappe.model.document import Document


class Funnel(Document):
    @frappe.whitelist()
    def publish(self):
        if self.status == "published":
            raise frappe.ValidationError("Funnel is already published")
        self.reload()
        self.status = "published"
        self.archived = 0
        self.save()
        new_published_funnel = frappe.new_doc("Funnel Published")
        new_published_funnel.funnel = self.name
        new_published_funnel.published = 1
        new_published_funnel.insert()

    @frappe.whitelist()
    def unpublish(self):
        previous_published_funnels = frappe.get_all(
            "Funnel Published",
            filters={"funnel": self.name, "published": 1},
            fields=["name"],
            as_list=False,
        )
        for previous_funnel in previous_published_funnels:
            previous_funnel_doc = frappe.get_doc(
                "Funnel Published", previous_funnel.name
            )
            previous_funnel_doc.published = 0
            previous_funnel_doc.save()

    @frappe.whitelist()
    def archive(self):
        self.unpublish()
        self.reload()
        self.archived = 1
        self.save()

    @frappe.whitelist()
    def unarchive(self):
        self.reload()
        self.archived = 0
        self.status = "draft"
        self.save()

    def update_status(self):
        pre_doc = self.get_doc_before_save()
        if self.archived:
            if self.status != "archived":
                self.status = "archived"
                self.save()
        elif not self.status:
            self.status = "draft"
            self.save()
        elif pre_doc:
            if self.status == "published" and pre_doc.status == "published":
                self.status = "updated"
                self.save()

    def can_write(self):
        user = frappe.session.user

        if user == "Administrator" or self.owner == user:
            return True

        user_roles = [
            role_dict["role"]
            for role_dict in frappe.get_all(
                "Has Role", filters={"parent": user}, fields=["role"]
            )
        ]

        if not len(user_roles):
            return False

        doc_before_save = self.get_doc_before_save()

        funnel_access = doc_before_save.funnel_access
        if not len(funnel_access):
            return False

        for access in funnel_access:
            if access.role in user_roles and access.can_modify:
                return True

        return False

    def on_update(self):
        if not self.can_write():
            frappe.throw("You don't have permission to modify this funnel")
        self.update_status()


@frappe.whitelist()
def check_funnel_permission():
    user_id = frappe.session.user
    funnels = frappe.get_all("Funnel", fields=["*"], filters={"owner": user_id})
    if user_id != "Administrator":
        roles = frappe.get_roles(user_id)
        if (
            "Funnel Admin" not in roles
            and "Funnel Manager" not in roles
            and len(funnels) == 0
        ):
            return False
        else:
            return True

    return True
