from nextai.config.api import HOST_NAME
from nextai.utils import send_authorized_core_request


def extract_data_from_text(text, trigger_text, data_type):
    print(text)
    print(trigger_text)
    print(data_type)
    messages = [
        {
            "role": "system",
            "content": "you have to create prefill data for a form from a a text provided which is returned by user,"
            + "when user sends that text a command is triggered other than the trigger associated part from the"
            + "text can be use to extract data, you would get the text, data structure and the text by user,"
            + "all the fields are optional, if no matched data is found for certain keys then ignore those keys",
        },
        {
            "role": "user",
            "content": f"""trigger text:
{trigger_text}""",
        },
        {
            "role": "user",
            "content": f"""text:
{text}""",
        },
        {
            "role": "user",
            "content": f"""data structure:
{data_type}""",
        },
        {
            "role": "user",
            "content": "return a single json object maintaining the data structure, "
            + "if no matched data found return empty object",
        },
    ]

    payload = {
        "messages": messages,
    }
    headers = {
        "Content-Type": "application/json",
        "origin": HOST_NAME,
    }

    response = send_authorized_core_request(
        payload,
        "POST",
        "chatnext_core.clients.ai_client.json_answer",
        headers,
    ).json()
    return response["message"]
