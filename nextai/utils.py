import json

import requests


def create_response(type, message):
    return {
        "msg": type,
        "data": message
    }


def send_request(url, payload, method="GET", headers=None):
    if headers is None:
        headers = {}
    headers = {
        'Content-Type': 'application/json',
        **headers
    }
    response = requests.request(method, url, headers=headers, data=json.dumps(payload, default=str))
    return response
