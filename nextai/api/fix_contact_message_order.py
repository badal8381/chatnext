import frappe


@frappe.whitelist()
def fix_up():
    values = {}
    frappe.db.sql("""
             UPDATE    tabContact c
                SET       custom_last_message_interaction = (
                  select creation from `tabWhatsApp Message` w
                                  where w.`to` = c.name or w.`from` = c.name
                                  order by creation desc limit 1
                  );
            """, values=values, as_dict=1)
    frappe.db.sql("""
               UPDATE    tabContact c
                    SET       custom_last_message_interaction = '1999-01-01 21:39:15.000000'
                 where custom_last_message_interaction is null;

            """, values=values, as_dict=1)
    return "done"
