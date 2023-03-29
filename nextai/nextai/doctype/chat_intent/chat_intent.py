# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
import openai
import json

class ChatIntent(Document):
	pass



# Set up your OpenAI API key
openai.api_key = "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"

def chat_with_gpt(messages):
    response = openai.ChatCompletion.create(
    model="gpt-3.5-turbo",
    messages=messages
    )
    print("_____response_____")
    message = response.choices[0].message.content
    return message

@frappe.whitelist()
def create_chat_intent(**req):
    openai_messages = [{'role': 'user', 'content': """
            You are NEXTUI a chat prompt generator for Frappe chatbot software. You have to generate all possible prompts on the provided {prompt_idea}
            Example Response: {prompt_idea} = Lead
            [{
            "intent":"create lead",
            "description":"create lead",
            "code":{
            "reply":"Hey can you tell me more about the lead?",
            "intent":"create lead"
            "thoughts":["I need to have lead basic details to create a lead","I will ask the details to the user"]
            }
            },
            {
            "intent":"create lead",
            "description":"Create Lead chinmay kulkarni chinmay@hybrowlabs.com",
            "code":{
            "action":{
            "doctype": "Lead",
            "first_name": "Chinmay",
            "last_name":"Kulkarni",
            "company_name": "Hybrowlabs",
            "email_id": "chinmay@hybrowlabs.com",
            "mobile_no": "",
            },
            "intent":"create lead",
            "execution_type":"get_doc",
            thoughts:["Email gives me orgnanization name Hybrowlabs", "I have sufficient data to create a lead"]
            }
            }]
            You will be given such prompt_idea. You have to output machine readable valid json like the one provided above. 
            Create the same for the prompt_idea
    """+req.get('prompt')}]
    resp = chat_with_gpt(openai_messages).strip().replace('\\', '').replace("\n","")
    try:
        resp = json.loads(resp)
        for item in resp:
            try:
                doc = frappe.get_doc({
                    'doctype':'Chat Intent',
                    'intent':item.get('intent'),
                    'description':item.get('description'),
                    'code': json.dumps(item.get('code'),indent=2)
                })
                doc.insert()
            except Exception as e:
                print(e)
    except Exception as e:
        return e
    return resp


