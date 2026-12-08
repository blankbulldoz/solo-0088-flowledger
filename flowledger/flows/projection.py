from .elements import address_pair, integer


def project(fields, values, context, sampling):
    src, dst = address_pair(fields, values)
    ingress = integer(fields, values, 10, 4)
    start, end = (integer(fields, values, code, 8, exact=True) for code in (152, 153))
    octets, packets = (integer(fields, values, code, 8) for code in (1, 2))
    if src is None or None in (ingress, start, end, octets, packets) or end < start:
        return None
    return {**context, 'source': src, 'destination': dst, 'ingress': ingress,
            'start': start, 'end': end, 'octets': octets, 'packets': packets,
            'sport': integer(fields, values, 7, 2, exact=True),
            'dport': integer(fields, values, 11, 2, exact=True),
            'protocol': integer(fields, values, 4, 1, exact=True), 'sampling': sampling.get(ingress)}
