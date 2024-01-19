# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import frappe
# import frappe
from frappe.model.document import Document


class FunnelPublished(Document):
    def after_insert(self):
        self.published = 1
        funnel = frappe.get_doc("Funnel", self.funnel)
        definitions = funnel.funnel_definition
        id_maps = {}
        if not definitions:
            return

        for row in definitions:
            id_maps[row.id] = self.name + "-" + row.id

        for row in definitions:
            if row.element_type == "edge":
                try:
                    row.source = id_maps[row.source]
                    row.target = id_maps[row.target]
                except KeyError:
                    # remove edge from definition of main funnel
                    row.delete()
                    # remove edge from definition here
                    definitions.remove(row)
            row.id = id_maps[row.id]

        defination_jsons = [definition.as_dict() for definition in definitions]

        for defination_json in defination_jsons:
            defination_json.pop("name")
            def_doc = frappe.new_doc("Funnel Definition")
            def_doc.update(defination_json)
            self.funnel_definition.append(def_doc)

        # un publish all other published funnels
        previous_published_funnels = frappe.get_all(
            "Funnel Published",
            filters={"funnel": self.funnel, "published": 1, "name": ("!=", self.name)},
            fields=["name"],
            as_list=False,
        )
        self.save()
        for previous_funnel in previous_published_funnels:
            previous_funnel_doc = frappe.get_doc("Funnel Published", previous_funnel.name)
            previous_funnel_doc.published = 0
            previous_funnel_doc.save()
