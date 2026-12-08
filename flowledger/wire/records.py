from .errors import Invalid
from .fields import VARIABLE, read_value
from .reader import Reader


def data_records(fields, payload, offset):
    r = Reader(payload)
    minimum = sum(1 if field.size == VARIABLE else field.size for field in fields)
    while len(r) >= minimum:
        start = offset + r.at
        values = tuple(read_value(r, field) for field in fields)
        yield start, values
    if not r.zero_tail():
        raise Invalid('数据集合剩余内容无法构成记录或零填充')
