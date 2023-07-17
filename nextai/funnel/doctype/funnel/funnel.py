# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document



class Funnel(Document):
    cache = frappe.cache()
    whitelisted_doc_cache_key_name = 'whitelisted_doctypes'
    
    def on_change(self):
        frappe.enqueue(self.whitelist_cron)
    
    @staticmethod
    def is_whitelisted(self, method):
        docs = Funnel.cache.get_value(Funnel.whitelisted_doc_cache_key_name)
        if self.doctype in docs:
            return True
        else:
            return False
        
            
    @staticmethod
    def whitelist_cron():
        values = {
        }
        nodes = frappe.db.sql("""
            SELECT 
                JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.doctypeName')) as `doctype`
            FROM 
                `tabFunnel Definition`
            WHERE 
                `element_type` = 'trigger'
        	""", values=values, as_dict=1)
        Funnel.cache.delete(Funnel.whitelisted_doc_cache_key_name)
        Funnel.cache.set_value(Funnel.whitelisted_doc_cache_key_name, list(map(lambda node: node['doctype'], nodes)))
        return 
