from .html import fragment, h, href, page, table


def render(key, sheet):
    query, totals = sheet['query'], sheet['totals']
    groups = table(('会话', '观测域', '入口', '采样覆盖', '实测字节', '实测包', '完整估值字节', '已知估值小计'),
                   ((r['session'], r['domain'], r['ingress'], f"{r['known_rows']} / {r['rows']}",
                     r['observed_octets'], r['observed_packets'], r['estimated_octets'], r['known_estimated_octets'])
                    for r in sheet['groups']))
    rows = table(('消息／偏移', '会话／观测域', '入口', '起点（毫秒）', '终点（毫秒）', '源 → 目的',
                  '实测字节', '实测包', '采样证据'),
                 ((f"{r['message']} / {r['offset']}", f"{r['session']} / {r['domain']}", r['ingress'],
                   r['start'], r['end'], f"{r['source']} → {r['destination']}", r['octets'], r['packets'],
                   (f"×{r['sampling']['rate']} @ {r['sampling']['message']}/{r['sampling']['offset']}"
                    if r['sampling'] else '未知')) for r in sheet['rows']))
    fields = {f'q_{name}': h(query.get(name, '')) for name in ('from', 'to', 'session', 'domain', 'ingress', 'peer_a', 'peer_b')}
    base = f'/captures/{key}'
    hidden = ''.join(f'<input type="hidden" name="{h(k)}" value="{h(v)}">' for k, v in query.items())
    body = fragment('worksheet.html').substitute(key=key, rows=rows, groups=groups, **fields,
             csv=href(base + '/detail.csv', query), hidden=hidden,
             scale=f"{totals['known_rows']} / {totals['rows']}", observed=f"{totals['observed_octets']:,}",
             estimated=(f"{totals['estimated_octets']:,}" if totals['estimated_octets'] is not None else '未知'))
    return page('计量工作纸', '计量工作纸', body)
