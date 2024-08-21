import json

from nextai.config.api import HOST_NAME
from nextai.utils import send_authorized_core_request


def find_best_ai_text_match(options: list[str], text: str):
    text = text.strip().lower()
    options = [option.strip().lower() for option in options]
    options_string = "\n".join(options)
    messages = [
        {
            "role": "system",
            "content": "you have to find the best match for the given text from the provided options. "
            + "you have match with not only the text but also the intent. "
            + "you have to return the best match and the percentage of similarity. "
            + "if you cannot find any match return 0 as percentage and empty string as option.",
        },
        {
            "role": "user",
            "content": f"""text:
{text}

options:
{options_string}""",
        },
        {
            "role": "user",
            "content": 'return a single json object with the keys "percentage" (float number) and "option" (string)',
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

    if not response.get("message"):
        raise Exception(json.dumps(response))

    reply = response["message"]
    match_data = json.loads(reply)

    matched_option = match_data.get("option")
    matched_percentage = match_data.get("percentage")

    if matched_percentage > 20:
        return matched_option
    else:
        return None


def find_best_text_match(options: list[str], text: str):
    text = text.strip().lower()
    options = [option.strip().lower() for option in options]

    best_matches = []
    for option in options:
        if option == text:
            return option

    for option in options:
        if option in text:
            best_matches.append(option)
    if len(best_matches) == 1:
        return best_matches[0]

    if len(best_matches) == 0:
        for option in options:
            if text in option:
                best_matches.append(option)
        if len(best_matches) == 1:
            return best_matches[0]

    return find_best_ai_text_match(options, text)
