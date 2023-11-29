from nextai.funnel.doctype.funnel_task.actions.send_audio_message_whatsapp import send_funnel_whatsapp_message


def send_file_message_whatsapp(action_node, variables):
    return send_funnel_whatsapp_message(action_node, variables, "Document")
