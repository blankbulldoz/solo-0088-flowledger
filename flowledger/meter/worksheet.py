from .query import normalize
from .scopes import select
from .totals import Totals


def calculate(replay, raw):
    query = normalize(raw)
    rows = list(select(replay['flows'], query))
    groups = {}
    grand = Totals()
    for row in rows:
        key = row['session'], row['domain'], row['ingress']
        groups.setdefault(key, Totals()).add(row)
        grand.add(row)
    return {'query': query, 'totals': grand.report(), 'rows': rows,
            'groups': [{'session': session, 'domain': domain, 'ingress': ingress, **totals.report()}
                       for (session, domain, ingress), totals in sorted(groups.items())]}
