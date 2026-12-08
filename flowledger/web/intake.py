import json
from .html import fragment, h, page, ROOT


def sample_capture():
    return json.loads((ROOT / 'examples' / 'cape.json').read_text(encoding='utf-8'))


def landing(catalog):
    entries = ''.join(f'<li><a href="/captures/{row["key"]}">{h(row["name"])}</a>'
                      f'<code>{row["key"][:12]}</code></li>' for row in catalog.index())
    content = fragment('intake.html').substitute(entries=entries or '<li>尚未保存录制。</li>')
    return page('采集入口', '采集入口', content)


def receipt_page(receipt):
    key, capture = h(receipt['key']), h(receipt['capture_key'])
    body = (f'<section class="panel"><h1>交接件已复算</h1><p class="digest">{key}</p>'
            f'<p><a class="button" href="/captures/{capture}">查看录制</a> '
            f'<a href="/api/handoffs/{key}">下载交接件</a></p></section>')
    return page('交接件', '交接件', body)
