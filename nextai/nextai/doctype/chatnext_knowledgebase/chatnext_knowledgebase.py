# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import frappe
import requests
from bs4 import BeautifulSoup
from frappe.model.document import Document

from nextai.utils import send_authorized_core_request


class ChatNextKnowledgebase(Document):
    def after_save(self):
        self.embed_data()

    def embed_data(self):
        data = {'data': self.as_json()}
        method = "chatnext_core.qdrant.create_knowledgebase"
        return send_authorized_core_request(data, 'POST', method)

    def create_sitemap_entry(self, xml):
        soup = make_soup(xml)
        urls = get_xml_urls(soup)
        for url in urls:
            if not frappe.db.exists("Sources", {'parent': self.name, 'source': url}):
                self.append("sources", {
                    'source_type': "URL",
                    "source": url
                })
        self.save()
        return 1

    def make_soup(url):
        r = requests.get(url)
        soup = BeautifulSoup(r.text, 'lxml')
        return soup

    def get_xml_urls(soup):
        urls = [loc.string for loc in soup.find_all('loc')]
        return urls


@frappe.whitelist()
def import_sitemap(doc, xml):
    try:
        doc = frappe.get_doc("AI Knowledgebase", doc)
        return doc.create_sitemap_entry(xml)
    except Exception as e:
        frappe.logger("sitemap").exception(e)
        return {'error': e}
