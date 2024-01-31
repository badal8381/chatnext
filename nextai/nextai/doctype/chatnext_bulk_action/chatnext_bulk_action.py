# Copyright (c) 2024, Hybrowlabs Technologies and contributors
# For license information, please see license.txt
import ast
from datetime import datetime

import frappe
from frappe.desk.reportview import is_virtual_doctype, get_controller, compress, execute
from frappe.model.document import Document
from frappe.utils import now

from nextai.funnel.doctype.funnel_task.triggers.on_manual_trigger import trigger


@frappe.whitelist()
def create_bulk_action():
    request_data = frappe.request.get_data(as_text=True)
    parsed_request = frappe.parse_json(request_data)

    doctype = parsed_request.get("doctype")
    filters = ast.literal_eval(parsed_request.get("filters"))
    funnel = parsed_request.get("funnel_definition")
    label = parsed_request.get("label")

    if not parsed_request.get("specific_day"):
        parsed_request["sunday"] = True
        parsed_request["monday"] = True
        parsed_request["tuesday"] = True
        parsed_request["wednesday"] = True
        parsed_request["thursday"] = True
        parsed_request["friday"] = True
        parsed_request["saturday"] = True

    if not parsed_request.get("specific_time"):
        parsed_request["from_time"] = "00:00:00"
        parsed_request["to_time"] = "23:59:59"

    if doctype:
        args = {
            'doctype': doctype,
            'fields': ['name'],
            'filters': filters,
        }

        if is_virtual_doctype(args['doctype']):
            controller = get_controller(args['doctype'])
            data = compress(controller.get_list(args))
        else:
            data = compress(execute(**args), args=args)

        if data and data.get("values"):

            action_list_doc = frappe.new_doc('ChatNext Bulk Action List')
            action_list_doc.label = label

            for value in data.get("values"):
                CB_BA_doc = frappe.new_doc("CN BA List Item")
                CB_BA_doc.doc_type = args['doctype']
                CB_BA_doc.docname = value[0]
                action_list_doc.append("documents", CB_BA_doc)

            action_list_doc.insert()
            action_list_doc.reload()

            if action_list_doc.name and funnel:
                action_doc = frappe.new_doc('ChatNext Bulk Action')
                action_doc.update({
                    **parsed_request,
                    'list': action_list_doc.name,
                    'funnel_definition': funnel,
                    'label': label,
                })

                action_doc.insert()


def get_published_definition(funnel_name, doctype):
    values = {
        'funnel_name': funnel_name,
        'doctype': doctype,
    }

    definitions = frappe.db.sql("""
            SELECT *
            FROM `tabFunnel Definition`
            WHERE `element_type` = 'Trigger'
            AND parenttype = 'Funnel Published'
            AND parent IN (
                SELECT name
                FROM `tabFunnel Published`
                WHERE published = 1
                and funnel = %(funnel_name)s
            )
            AND type = 'manual_trigger'
            AND JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.doctype')) = %(doctype)s
        """, values=values, as_dict=1)
    return definitions[0].name if definitions and len(definitions) > 0 else None


weekday_array = [
    'monday',
    'tuesday',
    'wednesday',
    'thursday',
    'friday',
    'saturday',
    'sunday',
]


class ChatNextBulkAction(Document):
    def before_validate(self):
        if self.funnel_definition:
            definition = frappe.get_doc("Funnel Definition", self.funnel_definition)
            published_funnel = frappe.get_doc("Funnel Published", definition.parent)
            funnel = frappe.get_doc("Funnel", published_funnel.funnel)
            self.definition_id = definition.id
            self.funnel = funnel.name

    def can_execute(self):
        current_datetime = datetime.strptime(now(), '%Y-%m-%d %H:%M:%S.%f')

        # check weekday
        current_weekday = weekday_array[current_datetime.weekday()]
        can_execute = self.get(current_weekday) and True

        # check interval
        if can_execute:
            min_time_difference = self.time_interval * 60
            last_execution_time = self.last_execution_time
            can_execute = ((not last_execution_time) or
                           (current_datetime - last_execution_time).total_seconds() > min_time_difference)

        # check time range
        if can_execute and self.from_time and self.to_time:
            to_hour, to_minute, to_second = (int(x) for x in str(self.to_time).split(':'))
            from_hour, from_minute, from_second = (int(x) for x in str(self.from_time).split(':'))
            hour, minute, second = current_datetime.hour, current_datetime.minute, current_datetime.second
            to_time = (to_hour * 60 + to_minute) * 60 + to_second
            from_time = (from_hour * 60 + from_minute) * 60 + from_second
            time_c = (hour * 60 + minute) * 60 + second
            can_execute = from_time <= time_c <= to_time

        return can_execute

    def get_next_item(self):
        values = {
            # 'item_names': [i.list_item for i in self.items],
            "list_name": self.list,
            'name': self.name,
        }
        next_item = frappe.db.sql("""            
        select * from `tabCN BA List Item` 
            where parent = %(list_name)s  and 
            name not in (
                select list_item from `tabCN BA Item`
                where parent = %(name)s
            )
            LIMIT 1
            """, values, as_dict=1)
        if next_item and len(next_item) > 0:
            return next_item[0]

    def execute_immediately(self):
        values = {
            # 'item_names': [i.list_item for i in self.items],
            "list_name": self.list,
            'name': self.name,
        }
        list_items = frappe.db.sql("""            
            select * from `tabCN BA List Item` 
                where parent = %(list_name)s  and 
                name not in (
                    select list_item from `tabCN BA Item`
                    where parent = %(name)s
                )
        """, values, as_dict=1)

        if not list_items:
            return

        if not len(list_items):
            return

        sequence = max([i.sequence for i in self.items]) + 1 if self.items and len(self.items) else 1
        for list_item in list_items:
            variables = {
                'sequence': sequence,
            }
            funnel_definition = get_published_definition(self.funnel, list_item.doc_type)
            workflow_id = None
            if funnel_definition:
                workflow_id = trigger(funnel_definition, list_item.doc_type, list_item.docname, variables)
            new_item = frappe.new_doc("CN BA Item")
            new_item.update({
                "doctype": "CN BA Item",
                "list_item": list_item.name,
                "workflow": workflow_id,
                "sequence": sequence,
            })
            self.reload()
            self.items.append(new_item)
            self.save(ignore_permissions=True)
            sequence += 1

        self.reload()
        self.last_execution_time = datetime.strptime(now(), '%Y-%m-%d %H:%M:%S.%f')
        self.status = "completed"
        self.save(ignore_permissions=True)

    def execute(self):
        if self.initiate_immediately:
            self.execute_immediately()

            return

        next_item = self.get_next_item()
        if not next_item:
            self.status = "completed"
            self.save(ignore_permissions=True)
            return
        sequence = max([i.sequence for i in self.items]) + 1 if self.items and len(self.items) else 1
        variables = {
            'sequence': sequence,
        }
        funnel_definition = get_published_definition(self.funnel, next_item.doc_type)
        workflow_id = None
        if funnel_definition:
            workflow_id = trigger(funnel_definition, next_item.doc_type, next_item.docname, variables)
        new_item = frappe.new_doc("CN BA Item")
        new_item.update({
            "doctype": "CN BA Item",
            "list_item": next_item.name,
            "workflow": workflow_id,
            "sequence": sequence,
        })
        self.reload()
        self.items.append(new_item)
        self.last_execution_time = datetime.strptime(now(), '%Y-%m-%d %H:%M:%S.%f')
        self.save(ignore_permissions=True)


def every_minute():
    bulk_actions = frappe.get_all(
        "ChatNext Bulk Action",
        filters={"status": "enabled"}
    )
    for bulk_action in [frappe.get_doc("ChatNext Bulk Action", ba.name) for ba in bulk_actions]:
        try:
            if bulk_action.can_execute():
                bulk_action.execute()
        except Exception as e:
            frappe.log_error(f"Error while executing bulk action {bulk_action.name}", frappe.get_traceback())
