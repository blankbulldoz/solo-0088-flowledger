from ..meter.worksheet import calculate
from ..replay.capture import normalize
from ..replay.engine import replay
from ..wire.errors import Invalid
from .canonical import digest, encode


METHOD = 'ipfix-tcp-capture-v1/start-window-v1'


def seal(capture, raw_query, result):
    sheet = calculate(result, raw_query)
    body = {'format': 1, 'method': METHOD, 'capture_key': digest(capture), 'capture': capture,
            'query': sheet['query'], 'result': {'totals': sheet['totals'], 'groups': sheet['groups'],
                                                'rows_digest': digest(sheet['rows'])}}
    return {**body, 'key': digest(body)}


def verify(candidate):
    if not isinstance(candidate, dict) or candidate.get('method') != METHOD:
        raise Invalid('交接件格式或计算口径不受支持')
    capture = normalize(candidate.get('capture'))
    expected = seal(capture, candidate.get('query'), replay(capture))
    try:
        identical = encode(candidate) == encode(expected)
    except (ValueError, TypeError, RecursionError):
        identical = False
    if not identical:
        raise Invalid('交接件内容与独立复算不一致')
    return expected
