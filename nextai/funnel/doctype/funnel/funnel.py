# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

from nextai.funnel.doctype.funnel.funnel_permission import has_super_permission


class Funnel(Document):
    def verify_nodes(self):
        trigger_nodes = [
            node for node in self.funnel_definition if node.element_type == "Trigger"
        ]
        public_nodes = [
            node
            for node in trigger_nodes
            if node.type in ["chatnext_assistant_public_trigger"]
        ]
        if self.funnel_type == "Public":
            if len(public_nodes) != 1:
                raise frappe.ValidationError(
                    "You can/must have only one public trigger node"
                )
            invalid_triggers = [
                node.type
                for node in trigger_nodes
                if node.type
                not in ["chatnext_assistant_public_trigger", "on_funnel_trigger"]
            ]
            if len(invalid_triggers):
                raise frappe.ValidationError(
                    f"You cannot use these triggers in public funnel: {', '.join(invalid_triggers)}"
                )
        else:
            if len(public_nodes) > 0:
                raise frappe.ValidationError(
                    "You cannot have public trigger node in private funnel"
                )

    @frappe.whitelist()
    def publish(self):
        if self.status == "published":
            raise frappe.ValidationError("Funnel is already published")
        self.reload()
        self.verify_nodes()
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
        doc_before_save = self.get_doc_before_save()
        if not doc_before_save:
            doc_before_save = self

        if doc_before_save.funnel_type != self.funnel_type:
            frappe.throw("cannot change funnel type")

        user = frappe.session.user
        if has_super_permission(user):
            return True

        user_roles = [
            role_dict["role"]
            for role_dict in frappe.get_all(
                "Has Role", filters={"parent": user}, fields=["role"]
            )
        ]

        if not len(user_roles):
            return False

        if doc_before_save.funnel_type == "Public":
            return False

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
