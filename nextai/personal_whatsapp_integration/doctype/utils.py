import requests

from nextai.config.api import WAHA_HOST, WAHA_API_KEY


def waha_api_dispatcher(method: str, url: str, payload=None):
    if payload is None:
        payload = {}

    header = {
        "X-Api-Key": WAHA_API_KEY,
        "accept": "*/*",
        "Content-Type": "application/json",
    }

    full_url = f"{WAHA_HOST}{url}"
    try:
        res = requests.request(method, full_url, headers=header, data=payload)
    except Exception as e:
        return None
    return res
