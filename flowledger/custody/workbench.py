from ..meter.worksheet import calculate
from ..replay.capture import normalize
from ..replay.engine import replay
from .canonical import digest
from .handoff import seal, verify


class Workbench:
    def __init__(self, catalog):
        self.catalog = catalog

    def intake(self, raw):
        capture = normalize(raw)
        outcome = replay(capture)
        key = digest(capture)
        self.catalog.put_capture(key, capture)
        return {'key': key, 'name': capture['name'], 'messages': len(outcome['messages']),
                'rejected': sum(row['status'] == 'rejected' for row in outcome['messages'])}

    def inspection(self, key):
        capture = self.catalog.capture(key)
        return capture, replay(capture)

    def worksheet(self, key, query):
        _, result = self.inspection(key)
        return calculate(result, query)

    def handoff(self, key, query):
        capture, result = self.inspection(key)
        receipt = seal(capture, query, result)
        self.catalog.put_receipt(receipt['key'], key, receipt)
        return receipt

    def receive(self, candidate):
        receipt = verify(candidate)
        self.catalog.put_receipt(receipt['key'], receipt['capture_key'], receipt)
        return receipt
