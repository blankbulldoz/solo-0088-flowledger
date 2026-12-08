"""可复用的合成采集构造器。输出录制格式 1。"""
from ipaddress import ip_address
import json
from struct import pack


A = '192.0.2.17'
B = '198.51.100.40'
ORIGIN = 1_770_000_000_000
COMMON = ((10, 4), (152, 8), (153, 8), (1, 8), (2, 4), (7, 2), (11, 2), (4, 1))
IP4 = ((8, 4), (12, 4)) + COMMON
IP6 = ((27, 16), (28, 16)) + COMMON


def field(code, size, enterprise=0):
    return pack('!HHI', code | 32768, size, enterprise) if enterprise else pack('!HH', code, size)


def template(key, fields, scope=None):
    return (pack('!HH', key, len(fields)) + (pack('!H', scope) if scope is not None else b'')
            + b''.join(field(*item) for item in fields))


def dataset(key, *parts):
    body = b''.join(parts)
    return pack('!HH', key, len(body) + 4) + body


def message(session, domain, sequence, *sets, seconds=0):
    body = b''.join(sets)
    data = pack('!HHIII', 10, len(body) + 16, ORIGIN // 1000 + seconds, sequence, domain) + body
    return {'session': session, 'hex': data.hex()}


def flow(start, end, octets, packets, ingress=7, src=A, dst=B, sport=51820, dport=443):
    return (ip_address(src).packed + ip_address(dst).packed
            + pack('!IQQQIHHB', ingress, ORIGIN + start, ORIGIN + end, octets, packets, sport, dport, 6))


def sample():
    s, t = 'cape-a', 'cape-b'
    standard = template(300, IP4)
    opts = template(301, ((10, 4), (34, 4)), 1)
    messages = [
        message(s, 42, 0xFFFFFFFE, dataset(2, standard), dataset(3, opts)),
        message(s, 42, 0xFFFFFFFE, dataset(301, pack('!II', 7, 10)),
                dataset(300, flow(100, 490, 101, 5)), seconds=1),
        message(s, 77, 10, dataset(2, template(300, IP6)),
                dataset(300, flow(150, 150, 71, 1, 9, '2001:db8::17', '2001:db8::40')), seconds=2),
        message(s, 42, 0, dataset(300, flow(210, 320, 119, 3, src=B, dst=A, sport=443, dport=51820),
                                flow(230, 840, 79, 3, ingress=9)), seconds=3),
        message(s, 42, 4, dataset(301, pack('!II', 7, 20)),
                dataset(300, flow(500, 1000, 137, 7)), seconds=4),
        message(s, 42, 6, dataset(2, pack('!HH', 300, 0)),
                dataset(300, flow(580, 700, 47, 2)), seconds=5),
        message(t, 42, 20, dataset(300, flow(700, 725, 95, 3)), seconds=6),
        message(s, 42, 9, dataset(2, template(300, IP4 + ((77, 65535, 32473),))),
                dataset(300, flow(800, 800, 41, 1), b'\x03abc', b'\x00'), seconds=7),
        message(s, 42, 10, dataset(301, pack('!II', 7, 99)), dataset(2, standard), seconds=8),
        message(s, 42, 11, dataset(300, flow(900, 1100, 53, 2), b'\xff\x00\xff', b'v' * 255), seconds=9),
        message(t, 42, 21, dataset(2, standard), dataset(300, flow(1000, 1030, 67, 2)), seconds=10),
        message(s, 42, 12, dataset(301, pack('!II', 7, 0)),
                dataset(300, flow(1020, 1150, 59, 4), b'\x00'), seconds=11),
        message(s, 42, 14, dataset(3, pack('!HH', 3, 0)),
                dataset(2, template(302, ((1, 4),))), dataset(302, pack('!I', 19)), seconds=12),
        message(s, 42, 14, dataset(300, flow(1150, 1200, 31, 1), b'\x00'), seconds=12),
    ]
    return {'format': 1, 'name': '岬角边缘采集', 'messages': messages}


if __name__ == '__main__':
    print(json.dumps(sample(), ensure_ascii=False, indent=2))
