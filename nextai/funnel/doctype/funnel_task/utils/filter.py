def match_filter(filter_data, text):
    filter_type = filter_data.get("filterType")
    filter_value = filter_data.get("filterValue")
    passed_value = text
    if filter_type == "regex":
        import re
        value = filter_value
        if not value:
            return False
        return re.match(value, passed_value)
    if filter_type == "contains":
        value = filter_value
        if not value:
            return False
        return value in passed_value
    if filter_type == "equals":
        value = filter_value
        if not value:
            return False
        return value == passed_value
    if filter_type == "notEquals":
        value = filter_value
        if not value:
            return False
        return value != passed_value
    if filter_type == "set":
        if not passed_value:
            return False
        return True
    if filter_type == "notSet":
        if passed_value:
            return False
        return True
    return False


def match_filters(filters_data, text):
    if not filters_data:
        return False
    for filter_data in filters_data:
        if not match_filter(filter_data, text):
            return False
    return True
