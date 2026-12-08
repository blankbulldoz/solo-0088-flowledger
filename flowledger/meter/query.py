from ipaddress import ip_address
from ..wire.errors import Invalid


UINT32 = 2**32 - 1
UINT64 = 2**64 - 1


def normalize(raw):
    if not isinstance(raw, dict) or set(raw) - {'from', 'to', 'session', 'domain', 'ingress', 'peer_a', 'peer_b'}:
        raise Invalid('工作纸查询含未知字段')
    query = {}
    for key, limit in (('from', UINT64), ('to', UINT64 + 1), ('domain', UINT32), ('ingress', UINT32)):
        if key in raw:
            value = raw[key]
            if type(value) is not int or not 0 <= value <= limit:
                raise Invalid(f'工作纸数值无效：{key}')
            query[key] = value
    if 'from' not in query or 'to' not in query or query['from'] >= query['to']:
        raise Invalid('工作纸需要有效的毫秒半开区间')
    if 'session' in raw:
        if not isinstance(raw['session'], str) or not raw['session'] or len(raw['session']) > 48:
            raise Invalid('工作纸会话标识无效')
        query['session'] = raw['session']
    if 'peer_a' in raw or 'peer_b' in raw:
        peers = [raw.get('peer_a'), raw.get('peer_b')]
        if not all(isinstance(value, str) and '%' not in value for value in peers):
            raise Invalid('需提供两个有效的无作用域 IP 地址')
        try:
            a, b = sorted(str(ip_address(value)) for value in peers)
        except ValueError as exc:
            raise Invalid('需提供两个有效的无作用域 IP 地址') from exc
        query.update(peer_a=a, peer_b=b)
    return query
