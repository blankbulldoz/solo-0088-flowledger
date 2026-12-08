from urllib.parse import parse_qsl
from ..wire.errors import Invalid
from ..meter.query import UINT64


QUERY_FIELDS = {'from', 'to', 'session', 'domain', 'ingress', 'peer_a', 'peer_b'}


def parse(text):
    try:
        pairs = parse_qsl(text, keep_blank_values=True, max_num_fields=12, errors='strict')
    except ValueError as exc:
        raise Invalid('参数编码或参数数量无效') from exc
    result = dict(pairs)
    if len(result) != len(pairs):
        raise Invalid('参数不能重复')
    return result


def bounded_decimal(s):
    if not 1 <= len(s) <= 21 or not s.isascii() or not s.isdecimal():
        raise Invalid('需要非负十进制整数')
    return int(s)


def worksheet_values(text):
    params = parse(text)
    if set(params) - QUERY_FIELDS:
        raise Invalid('工作纸查询含未知字段')
    if not params:
        return {'from': 0, 'to': UINT64 + 1}
    return {key: bounded_decimal(value) if key in ('from', 'to', 'domain', 'ingress') else value
            for key, value in params.items() if value != ''}
