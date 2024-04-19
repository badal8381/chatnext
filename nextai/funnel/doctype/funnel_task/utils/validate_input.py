import re


# Checks if the message is a numeric string or a number
def is_numeric_string(message):
    if isinstance(message, str):
        return message.isdigit()
    else:
        return isinstance(message, (int, float))


# Checks if the message is a valid email
def is_valid_email(email):
    email_pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(email_pattern, email) is not None


# Function to validate input based on specified validation type
def is_valid_input(message, validation_type):
    switcher = {
        "number": is_numeric_string(message),
        "email": is_valid_email(message)
    }
    return switcher.get(validation_type, True)
