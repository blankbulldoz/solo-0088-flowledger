from dataclasses import asdict, dataclass
from ..wire.errors import Invalid


@dataclass(frozen=True)
class Registered:
    definition: object
    revision: int
    message: int


class Registry:
    def __init__(self, active=None, revisions=None):
        self.active = {} if active is None else active
        self.revisions = {} if revisions is None else revisions

    def copy(self):
        return Registry(self.active.copy(), self.revisions.copy())

    def apply(self, definition, message):
        key, kind = definition.key, definition.kind
        old = self.active.get(key)
        if not definition.fields:
            withdrawn = [i for i, row in self.active.items() if row.definition.kind == kind
                         and (key == kind or i == key)]
            for i in withdrawn:
                del self.active[i]
            return {'kind': 'withdraw', 'template': key, 'affected': sorted(withdrawn)}
        if old and old.definition != definition:
            raise Invalid(f'模板 {key} 未撤回便更换定义')
        if old:
            return self.describe('refresh', old)
        revision = self.revisions.get(key, 0) + 1
        row = Registered(definition, revision, message)
        self.active[key] = row
        self.revisions[key] = revision
        return self.describe('define', row)

    @staticmethod
    def describe(kind, row):
        return {'kind': kind, 'template': row.definition.key, 'revision': row.revision,
                'defined_at': row.message, 'set_kind': row.definition.kind,
                'scope': row.definition.scope, 'fields': [asdict(x) for x in row.definition.fields]}
