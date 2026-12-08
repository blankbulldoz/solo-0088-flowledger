from functools import lru_cache
from html import escape
from pathlib import Path
from string import Template
from urllib.parse import urlencode


ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / 'assets'


def h(value):
    return '—' if value is None else escape(str(value), quote=True)


@lru_cache(maxsize=12)
def fragment(name):
    return Template((ASSETS / name).read_text(encoding='utf-8'))


def page(title, view, body):
    return fragment('layout.html').substitute(title=h(title), view=h(view), body=body)


def table(columns, rows, empty='没有符合条件的记录。'):
    head = ''.join(f'<th scope="col">{h(value)}</th>' for value in columns)
    body = ''.join('<tr>' + ''.join(f'<td>{h(value)}</td>' for value in row) + '</tr>' for row in rows)
    if not body:
        body = f'<tr><td class="empty" colspan="{len(columns)}">{h(empty)}</td></tr>'
    return f'<div class="scroll"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def href(path, query):
    return h(path + '?' + urlencode(query))
