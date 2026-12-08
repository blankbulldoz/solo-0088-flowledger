"""在临时工位通过同源 HTTP 复核生产路径。"""
import argparse
from contextlib import contextmanager
import csv
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from flowledger.custody.canonical import digest
from flowledger.custody.catalog import Catalog
from flowledger.custody.database import Database
from flowledger.custody.workbench import Workbench
from flowledger.web.server import open_server
from .make_capture import A, B, ORIGIN, sample


class Station:
    def __init__(self, port):
        self.base = f'http://127.0.0.1:{port}'
        self.key = ''

    def fetch(self, path, payload=None, status=200):
        data = None if payload is None else json.dumps(payload).encode()
        try:
            response = urlopen(Request(self.base + path, data=data), timeout=10)
        except HTTPError as exc:
            response = exc
        with response:
            assert response.status == status, (path, response.status, status)
            if response.headers.get_content_type() == 'application/json':
                return json.load(response)
            return response.read().decode()

    def intake(self):
        self.key = self.fetch('/api/captures', sample(), 201)['key']
        return self.key

    def raw(self):
        return self.fetch('/api/captures/' + self.key)

    def messages(self):
        return self.raw()['messages']

    def sheet(self, **query):
        return self.fetch('/api/captures/' + self.key + '/worksheet?' + urlencode(query))

    def seal(self, **query):
        return self.fetch('/api/captures/' + self.key + '/handoff', query, 201)


@contextmanager
def station(path):
    work = Workbench(Catalog(Database(path)))
    with open_server(0, work) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield Station(server.server_port)
        finally:
            server.shutdown()
            thread.join()


def intake(s, _):
    assert '打开岬角示例' in s.fetch('/')
    assert '岬角边缘采集' in s.fetch('/sample', {})
    assert s.intake() == s.key and len(s.fetch('/api/captures')) == 1
    assert s.fetch('/api/captures/' + s.key + '/raw') == sample()
    s.fetch('/api/captures', {'format': 2}, 400)


def templates(s, _):
    rows = s.messages()
    assert rows[0]['events'][0]['revision'] == 1
    assert rows[5]['events'][0]['affected'] == [300]
    assert rows[6]['events'][0]['kind'] == 'unresolved'
    assert rows[7]['events'][0]['revision'] == 2
    assert rows[8]['status'] == 'rejected' and not rows[8]['events']


def continuity(s, _):
    rows = s.messages()
    assert rows[3]['continuity']['expected'] == 0
    assert rows[4]['continuity']['distance'] == 2
    assert rows[7]['continuity']['status'] == 'anchor'
    assert rows[12]['count'] == 1 and rows[13]['continuity']['status'] == 'order_unknown'


def message(s, _):
    rows = s.raw()['records']
    long = next(r for r in rows if r['message'] == 10)
    assert long['revision'] == 2 and long['values'][-1]['enterprise'] == 32473
    assert bytes.fromhex(long['values'][-1]['hex']) == b'v' * 255
    assert not next(r for r in rows if r['message'] == 13)['projected']
    assert '字段证据' in s.fetch('/captures/' + s.key + '?message=10')
    s.fetch('/captures/' + s.key + '?message=0', status=400)


def sampling(s, _):
    rows = {r['message']: r for r in s.raw()['flows'] if r['ingress'] == 7}
    assert rows[2]['sampling']['rate'] == 10 and rows[5]['sampling']['rate'] == 20
    assert rows[10]['sampling']['message'] == 5 and rows[10]['sampling']['rate'] == 20
    assert rows[11]['sampling'] is None and rows[12]['sampling'] is None


def window(s, _):
    full = s.sheet()['totals']
    assert (full['rows'], full['observed_octets'], full['known_estimated_octets']) == (10, 758, 6820)
    assert full['estimated_octets'] is None
    query = {'from': ORIGIN + 210, 'to': ORIGIN + 230}
    view = s.sheet(**query)
    assert view['totals']['observed_octets'] == 119 and view['totals']['estimated_octets'] == 1190
    assert '计量工作纸' in s.fetch('/captures/' + s.key + '/worksheet?' + urlencode(query))
    s.fetch('/api/captures/' + s.key + '/worksheet?from=100&to=100', status=400)


def peers(s, _):
    query = {'from': ORIGIN, 'to': ORIGIN + 1200, 'domain': 42}
    result = s.sheet(**query, peer_a=A, peer_b=B)
    assert result == s.sheet(**query, peer_a=B, peer_b=A)
    assert {r['source'] for r in result['rows']} == {A, B} and len(result['rows']) == 9
    assert s.sheet(**query, peer_a=A, peer_b='203.0.113.1')['rows'] == []
    s.fetch('/api/captures/' + s.key + '/worksheet?' + urlencode({**query, 'peer_a': A}), status=400)


def csv_detail(s, _):
    raw = s.fetch('/captures/' + s.key + '/detail.csv')
    rows = list(csv.DictReader(StringIO(raw)))
    assert sum(int(r['octets']) for r in rows) == 758
    assert all(r['estimated_octets'] == '' for r in rows if r['sampling_rate'] == '')
    row = next(r for r in rows if r['message'] == '10')
    assert row['sampling_message'] == '5' and row['revision'] == '2'


def seal(s, _):
    query = {'from': ORIGIN, 'to': ORIGIN + 1200, 'peer_a': A, 'peer_b': B}
    closed = s.seal(**query)
    assert closed == s.seal(**{**query, 'peer_a': B, 'peer_b': A})
    assert s.fetch('/api/handoffs/' + closed['key']) == closed
    assert closed['result']['rows_digest'] == digest(s.sheet(**query)['rows'])
    s.fetch('/api/captures/' + s.key + '/handoff', {'from': 20, 'to': 19}, 400)


def receive(s, directory):
    closed = s.seal(**{'from': ORIGIN, 'to': ORIGIN + 1200})
    target = directory / 'recipient.sqlite3'
    with station(target) as remote:
        bad = {**closed, 'result': {**closed['result'], 'rows_digest': 'wrong'}}
        bad['key'] = digest({k: v for k, v in bad.items() if k != 'key'})
        remote.fetch('/api/handoffs', bad, 400)
        assert remote.fetch('/api/captures') == []
        assert remote.fetch('/api/handoffs', closed, 201) == closed
    with station(target) as restarted:
        assert restarted.fetch('/api/handoffs/' + closed['key']) == closed
        assert restarted.fetch('/api/captures')[0]['key'] == s.key


FLOWS = {'intake': intake, 'templates': templates, 'continuity': continuity, 'message': message,
         'sampling': sampling, 'window': window, 'peers': peers, 'csv': csv_detail,
         'seal': seal, 'receive': receive}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('workflow', choices=(*FLOWS, 'all'))
    selected = parser.parse_args().workflow
    with TemporaryDirectory(prefix='flowledger-check-') as tmp:
        directory = Path(tmp)
        with station(directory / 'capture.sqlite3') as server:
            server.intake()
            for name in FLOWS if selected == 'all' else (selected,):
                FLOWS[name](server, directory)
                print(f'{name}: 已复核')


if __name__ == '__main__':
    main()
