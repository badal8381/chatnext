import json

from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables,
)
from nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message import (
    create_print_file_url,
)


def create_print_file(action_node, variables):
    node_data = json.loads(action_node.data)
    doctype = node_data["doctype"]
    docname = format_with_variables(node_data["docname"], variables)
    variable_path = node_data["variable_path"]
    print_format = node_data.get("print_format", "standard") or "standard"
    path = create_print_file_url(
        doctype, docname, f"{doctype}-{docname}.pdf", print_format
    )
    variables[variable_path] = path
    return {}
