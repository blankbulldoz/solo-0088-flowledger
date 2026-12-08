import json
import re
from urllib.parse import urlsplit
from ..meter.csvfile import serialize
from ..wire.errors import Invalid
from .forms import bounded_decimal, parse, worksheet_values
from .html import ASSETS
from .inspection import inspect
from .intake import landing, receipt_page, sample_capture
from .metering import render


KEY = r'([0-9a-f]{64})'
CAPTURE = re.compile(r'(/api)?/captures/' + KEY + r'(/worksheet|/detail\.csv|/handoff|/raw)?\Z')
HANDOFF = re.compile(r'(/api)?/handoffs/' + KEY + r'\Z')


def get(handler, work):
    url = urlsplit(handler.path)
    match = CAPTURE.fullmatch(url.path)
    receipt = HANDOFF.fullmatch(url.path)
    if url.path == '/':
        handler.html(landing(work.catalog))
    elif url.path == '/assets/flowledger.css':
        handler.send(200, 'text/css; charset=utf-8', (ASSETS / 'flowledger.css').read_bytes())
    elif url.path == '/api/captures':
        handler.json(work.catalog.index())
    elif match:
        inspect_route(handler, work, match.groups(), url.query)
    elif receipt:
        api, key = receipt.groups()
        result = work.catalog.receipt(key)
        if api:
            handler.json(result, filename='flowledger-handoff.json')
        else:
            handler.html(receipt_page(result))
    else:
        handler.problem(404, '找不到此入口')


def inspect_route(handler, work, parts, params):
    api, key, view = parts
    if view == '/worksheet':
        sheet = work.worksheet(key, worksheet_values(params))
        if api:
            handler.json(sheet)
        else:
            handler.html(render(key, sheet))
    elif view == '/detail.csv':
        data = serialize(work.worksheet(key, worksheet_values(params))).encode('utf-8')
        handler.send(200, 'text/csv; charset=utf-8', data, 'flowledger-detail.csv')
    elif view == '/raw' and api:
        handler.json(work.catalog.capture(key))
    elif view is None:
        capture, result = work.inspection(key)
        if api:
            handler.json(result)
        else:
            values = parse(params)
            selected = bounded_decimal(values.get('message', '1'))
            if set(values) - {'message'} or not 1 <= selected <= len(result['messages']):
                raise Invalid('消息编号不在录制中')
            handler.html(inspect(key, capture, result, selected))
    else:
        handler.problem(404, '找不到此入口')


def post(handler, work):
    path = urlsplit(handler.path).path
    match = CAPTURE.fullmatch(path)
    if path == '/sample':
        result = work.intake(sample_capture())
        handler.redirect('/captures/' + result['key'])
    elif path in ('/api/captures', '/intake'):
        result = work.intake(payload(handler, 'capture'))
        if path == '/intake':
            handler.redirect('/captures/' + result['key'])
        else:
            handler.json(result, 201)
    elif match and match.group(3) == '/handoff':
        api, key, _ = match.groups()
        body = handler.body()
        query = json.loads(body) if api else worksheet_values(body)
        result = work.handoff(key, query)
        if api:
            handler.json(result, 201)
        else:
            handler.redirect('/handoffs/' + result['key'])
    elif path in ('/api/handoffs', '/receive'):
        result = work.receive(payload(handler, 'handoff'))
        if path == '/receive':
            handler.redirect('/handoffs/' + result['key'])
        else:
            handler.json(result, 201)
    else:
        handler.problem(404, '找不到此入口')


def payload(handler, name):
    body = handler.body()
    if handler.path.startswith('/api/'):
        return json.loads(body)
    return json.loads(parse(body).get(name, ''))
