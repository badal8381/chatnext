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
            previous_funnel_doc = frappe.get_doc("Funnel Published", previous_funnel.name)
            previous_funnel_doc.published = 0
            previous_funnel_doc.save()

    @frappe.whitelist()
    def archive(self):
        self.unpublish()
        self.reload()
        self.archived = 1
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

    def on_update(self):
        self.update_status()
