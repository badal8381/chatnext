# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class FunnelNode(Document):
    # @staticmethod
    # def get_current_data() -> dict[str, dict]:
    #     data = requests.get(f'{API_URL}/api/method/chatnext_core.funnel.doctype.funnel_node.api.get_all_funnel_nodes')
    #     return data.json().get('message')
    #
    # @staticmethod
    # def update_data(data: dict[str, dict]) -> None:
    #     pass
    #
    # def db_insert(self, *args, **kwargs):
    #     pass
    #
    # def load_from_db(self):
    #     docData = requests.get(
    #         f'{API_URL}/api/method/chatnext_core.funnel.doctype.funnel_node.api.get_funnel_node?name={self.name}')
    #     super(Document, self).__init__(docData.json().get('message') or {})
    #
    # def db_update(self, *args, **kwargs):
    #     pass
    #
    # def delete(self):
    #     pass
    #
    # @staticmethod
    # def get_list(args):
    #     data = FunnelNode.get_current_data()
    #     return data
    #
    # @staticmethod
    # def get_count(args):
    #     data = FunnelNode.get_current_data()
    #     return len(data)
    #
    # @staticmethod
    # def get_stats(args):
    #     return {}

    pass


# nextai.funnel.doctype.funnel_node.funnel_node.get_email_fields
@frappe.whitelist()
def get_email_fields(doctype):
    values = {
        'doctype': doctype
    }
    fields = frappe.db.sql("""
            select
            	name, label
            from `tabDocField`
            where
            	parent= %(doctype)s
             	and
              	((fieldtype='Link' and options='User') or (fieldtype='Link' and options='email') or (fieldtype='Link' and options='Contact') or (fieldtype='Link' and options='Phone'));
    """, values=values, as_dict=1)
    return fields
