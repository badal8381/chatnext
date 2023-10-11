import frappe


def create(action_data, task_data):
    key_field_map = action_data.get("dataGrid")
    answers = task_data.get("answers")
    lead = frappe.new_doc("Lead")
    for key_field in key_field_map:
        question_key = key_field.get("question_key")
        lead_field = key_field.get("lead_field")
        if question_key in answers:
            lead.set(lead_field, answers.get(question_key))
    lead.insert()
