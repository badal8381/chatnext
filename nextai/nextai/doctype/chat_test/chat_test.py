# Copyright (c) 2023, Hybrowlabs Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
import openai
import json

class ChatTest(Document):
    def before_save(self):
        self.reply = "Hello World"
        

def reply_chat(chat_message):
     # get action
	 action = "get_doc"
	 # get requirements for executing action
	 #execute action
	 #humanise the input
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