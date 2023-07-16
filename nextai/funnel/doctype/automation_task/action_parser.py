import frappe
import datetime
import json


def action_parser(funnel_node, self, method):
    funnel_node = {**funnel_node, 'data': json.loads(funnel_node.get('data'))}
    switcher = {
        'mail': _email_action_parser,
        'default': _default
    }

    return {'doctype': 'Automation Task', **switcher.get(funnel_node.get('type', 'default'))(funnel_node, self, method)}


def _email_action_parser(funnel_node, self, method):
    return {
        'type': 'Send Email',
        'start': frappe.utils.now(),
        'method': method,
        'document_type':self.doctype,
        'document': self.name,
        'email_template': funnel_node.get('data').get('emailTemplate'),
        'email_account': funnel_node.get('data').get('emailAccount'),
        'wait_time': 0
        # **self.as_dict()
    }


def _default(funnel_node, self, method):
    return {}
