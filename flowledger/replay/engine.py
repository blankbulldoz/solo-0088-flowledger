from ..wire.errors import Invalid
from ..wire.packets import unpack
from .decode import CaptureLimit, RecordBudget, decode
from .sequence import classify, next_sequence
from .sessions import Sessions


def replay(capture):
    messages, records, flows = [], [], []
    sessions = Sessions()
    budget = RecordBudget()
    for number, entry in enumerate(capture['messages'], 1):
        session = entry['session']
        item = {'number': number, 'session': session, 'status': 'rejected', 'count': None,
                'octets': len(entry['hex']) // 2, 'events': []}
        messages.append(item)
        try:
            packet = unpack(bytes.fromhex(entry['hex']))
        except Invalid as exc:
            sessions.interrupt(session)
            item['error'] = str(exc)
            continue
        state = sessions.get(session, packet.domain)
        item.update(domain=packet.domain, sequence=packet.sequence, export_time=packet.export_time,
                    continuity=classify(state.expected, packet.sequence))
        stage = state.stage()
        try:
            result = decode(packet, session, number, stage, budget)
        except CaptureLimit:
            raise
        except Invalid as exc:
            state.expected = None
            item['error'] = str(exc)
            continue
        count = result.data_count()
        stage.expected = next_sequence(packet.sequence, count)
        sessions.commit(session, packet.domain, stage)
        item.update(status='partial' if result.unknown else 'decoded', count=count, events=result.events)
        records.extend(result.records)
        flows.extend(result.flows)
    return {'messages': messages, 'records': records, 'flows': flows}
