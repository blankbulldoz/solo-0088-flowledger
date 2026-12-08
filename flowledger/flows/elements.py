from ipaddress import ip_address


def matching(fields, values, code):
    return [value for field, value in zip(fields, values)
            if field.element == code and field.enterprise == 0]


def integer(fields, values, code, width, exact=False):
    items = matching(fields, values, code)
    if (len(items) != 1 or not 1 <= len(items[0]) <= width
            or exact and len(items[0]) != width):
        return None
    return int.from_bytes(items[0], 'big')


def address_pair(fields, values):
    def get(code, length):
        items = matching(fields, values, code)
        return str(ip_address(items[0])) if len(items) == 1 and len(items[0]) == length else None

    pairs = [(get(8, 4), get(12, 4)), (get(27, 16), get(28, 16))]
    complete = [pair for pair in pairs if all(pair)]
    seen = [code for code in (8, 12, 27, 28) if matching(fields, values, code)]
    return complete[0] if len(complete) == 1 and len(seen) == 2 else (None, None)
