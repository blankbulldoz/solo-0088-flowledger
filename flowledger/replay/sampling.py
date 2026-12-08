from ..flows.elements import integer


def apply(rules, definition, values, message, offset):
    fields, count = definition.fields, definition.scope
    if count != 1 or fields[0].element != 10 or fields[0].enterprise != 0:
        return {'kind': 'options_unmapped', 'offset': offset}
    ingress = integer(fields[:count], values[:count], 10, 4)
    rate = integer(fields[count:], values[count:], 34, 4)
    if ingress is None or rate is None:
        return {'kind': 'options_unmapped', 'offset': offset}
    if rate:
        rules[ingress] = {'rate': rate, 'message': message, 'offset': offset}
    else:
        rules.pop(ingress, None)
    return {'kind': 'sampling', 'ingress': ingress, 'rate': rate or None, 'offset': offset}
