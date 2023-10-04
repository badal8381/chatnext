import frappe


def create(action_data, task_data):
    key_field_map = action_data.get("dataGrid")
    answers = task_data.get("answers")
    lead = frappe.new_doc("Lead")
    # print("answers", answers)
    # print("key_field_map", key_field_map)
    # print("lead", lead)
    for key_field in key_field_map:
        question_key = key_field.get("question_key")
        lead_field = key_field.get("lead_field")
        # print("checking", question_key, "in", answers)
        if question_key in answers:
            # print("setting", lead_field, "to", answers.get(question_key))
            lead.set(lead_field, answers.get(question_key))
    lead.insert()
