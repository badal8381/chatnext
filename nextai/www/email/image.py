import json
from datetime import datetime

import frappe


def get_context(context):
    request_url = frappe.request.url
    request_query = request_url.split('?')[1]

    mi_map_doc = frappe.get_doc('CN Email Image Map', {'image_id': request_query})
    open_timestamps = mi_map_doc.get("open_timestamps", "[]")
    open_timestamps = json.loads(open_timestamps)
    open_timestamps.append(datetime.strftime(frappe.utils.get_datetime(), '%Y-%m-%d %H:%M:%S'))
    mi_map_doc.open_timestamps = json.dumps(open_timestamps, default=str)
    mi_map_doc.view_count = len(open_timestamps)
    mi_map_doc.save(ignore_permissions=True)
    comm_name = mi_map_doc.get('communication')
    communication_doc = frappe.get_doc('Communication', comm_name)
    communication_doc.read_by_recipient = 1
    communication_doc.save(ignore_permissions=True)
    frappe.db.commit()

    return {}
