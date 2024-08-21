import frappe

from nextai.funnel.doctype.funnel_task.utils.executable_trigger_nodes import (
    get_executable_trigger_nodes,
)
from nextai.funnel.doctype.funnel_task.utils.get_fields import (
    get_all_fields,
    get_fields,
)


# nextai.funnel.doctype.funnel_task.api.get_doc_fields
@frappe.whitelist()
def get_doc_fields(doctype):
    return get_all_fields(doctype)


# nextai.funnel.doctype.funnel_task.api.get_doc_whatsapp_fields
@frappe.whitelist()
def get_doc_whatsapp_fields(doctype):
    # TODO: send only probable whatsapp fields
    values = {"doctype": doctype}
    fields = frappe.db.sql(
        """
        select
            fieldname, fieldtype, label
        from `tabDocField`
        where
            parent= %(doctype)s
            and hidden=0
        """,
        values=values,
        as_dict=1,
    )
    fields2 = frappe.db.sql(
        """
        select
            fieldname, fieldtype, label
        from `tabCustom Field`
        where
          dt=%(doctype)s
           and hidden=0
        """,
        values=values,
        as_dict=1,
    )
    all_fields = []
    for f in fields + fields2:
        field_name = f.get("fieldname")
        field_label = f.get("label")
        field_type = f.get("fieldtype")
        if field_name and field_label:
            all_fields.append(
                {
                    "fieldname": "trigger." + str(field_name),
                    "label": str(doctype) + "." + str(field_label),
                    "fieldtype": field_type,
                }
            )
    all_fields.append(
        {
            "label": "Connected Contact",
            "fieldname": "connected_contact",
            "fieldtype": "Contact",
        }
    )
    return all_fields


# nextai.funnel.doctype.funnel_task.api.get_doc_field_values
@frappe.whitelist()
def get_doc_field_values(doctype, field_name, limit=100, skip=0, unique=True):
    if not field_name:
        return []
    if not doctype:
        return []

    all_values = []
    values = {
        "doctype": f"tab%s" % doctype,
        "field_name": field_name,
        "limit": int(limit),
        "skip": int(skip),
    }
    sql = (
        "select `"
        + field_name
        + "` from `tab"
        + doctype
        + "` limit %(limit)s offset %(skip)s"
    )
    fetched_values = frappe.db.sql(sql, values=values, as_dict=1)

    # add unique values
    for value in fetched_values:
        field_value = value.get(field_name)
        if unique:
            if field_value not in all_values:
                all_values.append(field_value)
        else:
            all_values.append(field_value)

    return [{"value": value} for value in all_values]


# nextai.funnel.doctype.funnel_task.api.get_trigger_field_list_with_contact
@frappe.whitelist()
def get_trigger_field_list_with_contact(trigger_doc, field_type=None):
    trigger_fields = get_fields(trigger_doc, "trigger.")
    contact_fields = get_fields("Contact", "contact.")
    all_fields = [
        {"label": "Connected Contact", "value": "connected_contact", "type": "Contact"}
    ]

    if not field_type:
        all_fields = trigger_fields + contact_fields
    else:
        for trigger_field in trigger_fields:
            if trigger_field["type"] == field_type:
                all_fields.append(trigger_field)

    return all_fields


@frappe.whitelist()
def get_manual_trigger_funnels(doctype):
    if not isinstance(doctype, (list, tuple)):
        doctype = doctype.split(",")

    values = {
        "doctypes": doctype,
    }

    nodes = frappe.db.sql(
        """
        SELECT *, (SELECT funnel FROM `tabFunnel Published` WHERE name = `tabFunnel Definition`.parent) AS funnel_name
        FROM `tabFunnel Definition`
        WHERE `element_type` = 'Trigger' 
        AND parenttype = 'Funnel Published' 
        AND parent IN (
            SELECT name 
            FROM `tabFunnel Published`
            WHERE published = 1
        )
        AND type = 'manual_trigger' 
        AND JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.doctype')) IN %(doctypes)s
    """,
        values=values,
        as_dict=1,
    )

    return get_executable_trigger_nodes(nodes)


# nextai.funnel.doctype.funnel_task.api.get_chatnext_assistant_trigger_list
@frappe.whitelist()
def get_chatnext_assistant_trigger_list(
    route: str,
    page_type: str = "",
    page_name: str = "",
):
    if not route:
        raise frappe.ValidationError("Missing route")
    if page_type not in ["doctype", "doclist", "others", "workspace", ""]:
        raise frappe.ValidationError("Invalid page type")
    if page_type in ["doctype", "doclist", "workspace"]:
        if not page_name:
            raise frappe.ValidationError("Missing page name")
    values = {"page_name": page_name, "page_type": page_type, "route": route}

    # TODO: optimize this query
    nodes = frappe.db.sql(
        """
            SELECT *, JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.name_of_action')) as name_of_action,
             (SELECT funnel FROM `tabFunnel Published` WHERE name = `tabFunnel Definition`.parent) AS funnel_name
            FROM `tabFunnel Definition`
            WHERE `element_type` = 'Trigger' 
            AND parenttype = 'Funnel Published' 
            AND parent IN (
                SELECT name 
                FROM `tabFunnel Published`
                WHERE published = 1
            )
            AND type = 'chatnext_assistant_trigger'
            AND (
                JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.page_type')) = 'all' or (
                    %(page_type)s in ('doctype', 'doclist') and
                    JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.page_type')) = %(page_type)s and
                    JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.doctype')) = %(page_name)s
                ) or (
                    JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.page_type')) = 'route' and
                    JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.route')) = %(route)s
                ) or (
                    JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.page_type')) = 'regex' and
                    %(route)s regexp JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.regex')) 
                ) or (
                    %(page_type)s = 'workspace' and
                    JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.page_type')) = %(page_type)s and
                    JSON_UNQUOTE(JSON_EXTRACT(`data`, '$.workspace')) = %(page_name)s
                )
            )
        """,
        values=values,
        as_dict=1,
    )
    # TODO: optimize this
    return get_executable_trigger_nodes(nodes)


# nextai.funnel.doctype.funnel_task.api.get_on_submit_assistant_trigger_list
@frappe.whitelist()
def get_on_submit_assistant_trigger_list(doctype):
    if not doctype:
        raise frappe.ValidationError("Missing doctype")

    nodes = frappe.db.sql(
        """
            SELECT *
            FROM `tabFunnel Definition`
            WHERE
                element_type = 'Trigger'
                AND parenttype = 'Funnel Published'
                AND parent in (
                    select name
                    from `tabFunnel Published`
                    where
                        published = 1
                )
                AND `type` = 'on_submit_assistant_trigger'
                and JSON_UNQUOTE(
                    JSON_EXTRACT(`data`, '$.selectDoctype')
                ) = %(doctype)s
        """,
        values={"doctype": doctype},
        as_dict=1,
    )

    return nodes
