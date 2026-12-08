from dataclasses import dataclass
from .errors import Invalid
from .fields import specifiers
from .reader import Reader


@dataclass(frozen=True)
class Definition:
    key: int
    kind: int
    scope: int
    fields: tuple


def control_records(kind, payload):
    r = Reader(payload)
    while len(r):
        if len(r) < 4 and r.zero_tail():
            return
        key, count = r.number(2), r.number(2)
        if count == 0:
            if key < 256 and key != kind:
                raise Invalid('无效的模板撤回编号')
            yield Definition(key, kind, 0, ())
            continue
        if key < 256:
            raise Invalid('无效的模板编号')
        scope = r.number(2) if kind == 3 else 0
        if kind == 3 and not 0 < scope <= count:
            raise Invalid('选项作用域字段数无效')
        yield Definition(key, kind, scope, specifiers(r, count))
