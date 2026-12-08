from dataclasses import dataclass
from .errors import Invalid
from .reader import Reader


@dataclass(frozen=True)
class Packet:
    domain: int
    sequence: int
    export_time: int
    sets: tuple


def unpack(data):
    r = Reader(data)
    version, length = r.number(2), r.number(2)
    if version != 10 or length != len(data) or length < 16:
        raise Invalid('版本或消息长度无效')
    export_time, sequence, domain = (r.number(4) for _ in range(3))
    sets = []
    while len(r):
        start = r.at
        key, size = r.number(2), r.number(2)
        if size < 4 or key not in (2, 3) and key < 256:
            raise Invalid('集合编号或长度无效')
        sets.append((key, start, r.take(size - 4)))
    return Packet(domain, sequence, export_time, tuple(sets))
