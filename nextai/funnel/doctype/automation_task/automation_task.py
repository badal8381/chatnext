# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt


import frappe
from frappe.model.document import Document
import json
import datetime
from .action_parser import action_parser
from nextai.funnel.doctype.funnel.funnel import Funnel


class AutomationTask(Document):
    @staticmethod
    def is_whitelisted(self, method):
        if self.doctype == "Task":
            return True
        else:
            return False

    @staticmethod
    def get_node_edges(node_id):
        values = {
            'source': node_id
        }
        edges = frappe.db.sql("""
            SELECT
                *
            FROM `tabFunnel Definition`
            WHERE 
                element_type = 'edge' 
                and 
                source = %(source)s;
        """, values=values, as_dict=1)
        return edges

    @staticmethod
    def get_action_nodes_for_doctype_trigger(doctype):
        values = {
            'doctype': doctype
        }
        nodes = frappe.db.sql("""
           WITH trigger_elements AS (
                SELECT 
                    `id`
                FROM 
                    `tabFunnel Definition`
                WHERE 
                    `element_type` = 'trigger' AND
                    JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.doctypeName')) = %(doctype)s
            ),
            edge_elements AS (
                SELECT 
                    `target`
                FROM 
                    `tabFunnel Definition`
                WHERE 
                    `element_type` = 'edge' AND
                    `source` IN (SELECT `id` FROM trigger_elements)
            )
            SELECT 
                *
            FROM 
                `tabFunnel Definition`
            WHERE 
                `element_type` = 'action' AND
                `id` IN (SELECT `target` FROM edge_elements);
        """, values=values, as_dict=1)
        return nodes

# nextai.funnel.doctype.automation_task.automation_task.insert_detector_dum


@frappe.whitelist()
def insert_detector_dum():
    return insert_detector(frappe.get_doc('Task', 'TASK-2023-00018'), 'after_insert')


def insert_detector(self, method):
    if not Funnel.is_whitelisted(self, method):
        return
    funnel_nodes = AutomationTask.get_action_nodes_for_doctype_trigger(self.doctype)
    # dont go ahead if there is nothing in the list.
    if len(funnel_nodes) == 0:
        return
    return map(get_automation_task_from_action_node(self,method), funnel_nodes)


def get_automation_task_from_action_node(self, method):
    print(self, method)
    def _map_function(funnel_node):
        parsed = action_parser(funnel_node, self, method)
        return frappe.get_doc(parsed).insert()
    return _map_function



def datetime_handler(x):
    if isinstance(x, datetime.datetime):
        return x.isoformat()
    raise TypeError("Unknown type")