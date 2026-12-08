from ..flows.evidence import describe
from ..flows.projection import project
from ..wire.errors import Invalid
from ..wire.records import data_records
from ..wire.templates import control_records
from .sampling import apply


class Decoded:
    def __init__(self):
        self.events = []
        self.records = []
        self.flows = []
        self.unknown = False

    def data_count(self):
        return None if self.unknown else len(self.records)


def decode(packet, session, number, state, budget):
    output = Decoded()
    for key, position, payload in packet.sets:
        if key in (2, 3):
            for definition in control_records(key, payload):
                event = state.registry.apply(definition, number)
                output.events.append({**event, 'set_offset': position})
            continue
        registry = state.registry.active.get(key)
        if registry is None:
            output.unknown = True
            output.events.append({'kind': 'unresolved', 'template': key, 'set_offset': position,
                                  'payload_bytes': len(payload)})
            continue
        definition = registry.definition
        for offset, values in data_records(definition.fields, payload, position + 4):
            budget.consume(len(values))
            context = {'session': session, 'domain': packet.domain, 'message': number,
                       'template': key, 'revision': registry.revision, 'defined_at': registry.message,
                       'set_offset': position, 'offset': offset}
            flow = None
            if definition.kind == 3:
                output.events.append(apply(state.sampling, definition, values, number, offset))
            else:
                flow = project(definition.fields, values, context, state.sampling)
                if flow is not None:
                    output.flows.append(flow)
            output.records.append({**describe(definition.fields, values, context, flow),
                                   'role': 'options' if definition.kind == 3 else 'traffic'})
    return output


class CaptureLimit(Invalid):
    pass


class RecordBudget:
    def __init__(self):
        self.cells = 0
        self.rows = 0

    def consume(self, cells):
        self.cells += cells
        self.rows += 1
        if self.rows > 20_000 or self.cells > 160_000:
            raise CaptureLimit('录制解码规模超出 20000 条记录或 160000 个字段')
