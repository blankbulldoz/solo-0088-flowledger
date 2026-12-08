MODULUS = 2**32


def classify(previous, observed):
    if previous is None:
        return {'status': 'anchor', 'expected': None, 'distance': None}
    distance = (observed - previous) % MODULUS
    if not distance:
        status = 'aligned'
    elif distance < MODULUS // 2:
        status = 'gap'
    else:
        status = 'order_unknown'
        distance = None
    return {'status': status, 'expected': previous, 'distance': distance}


def next_sequence(observed, count):
    return None if count is None else (observed + count) % MODULUS
