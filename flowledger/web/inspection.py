from .html import fragment, h, page, table


STATUS = {'decoded': '已解码', 'partial': '有未解集合', 'rejected': '消息已拒绝'}
CONTINUITY = {'anchor': '建立基准', 'aligned': '连续', 'gap': '序号缺口', 'order_unknown': '顺序不确定'}
EVENT = {'define': '定义模板', 'refresh': '刷新模板', 'withdraw': '撤回模板', 'unresolved': '缺少模板',
         'sampling': '更新采样', 'options_unmapped': '未识别的选项'}


def inspect(key, capture, replay, message_number):
    messages = replay['messages']
    summary = ''.join(f'<span><strong>{sum(m["status"] == status for m in messages)}</strong> {label}</span>'
                      for status, label in STATUS.items())
    summaries = []
    for row in messages:
        n = row['number']
        status = row['status']
        selected = ' aria-current="true"' if n == message_number else ''
        summaries.append(f'<li><a href="?message={n}"{selected}><b>{n:02}</b> '
                         f'<span><strong>{h(row["session"])} · {h(row.get("domain"))}</strong>'
                         f'<small class="{status}">{STATUS[status]}</small></span></a></li>')
    item = messages[message_number - 1]
    events = table(('集合偏移', '事件', '模板', '代次', '证据'),
                   ((event.get('set_offset'), EVENT[event['kind']], event.get('template'),
                     event.get('revision'), explain(event)) for event in item['events']))
    records = table(('记录偏移', '类别', '模板／代次', '定义消息', '线级字段'),
                    ((row['offset'], '选项' if row['role'] == 'options' else '流' if row['projected'] else '未投影流',
                      f"{row['template']} / {row['revision']}", row['defined_at'],
                      ' · '.join(f"{f['enterprise']}:{f['element']}={f['hex']}" for f in row['values']))
                     for row in replay['records'] if row['message'] == message_number))
    continuity = item.get('continuity') or {}
    raw = capture['messages'][message_number - 1]['hex']
    body = fragment('capture.html').substitute(key=key, name=h(capture['name']), prefix=key[:12], summary=summary,
             rail=''.join(summaries), number=message_number, status=STATUS[item['status']],
             sequence=h(item.get('sequence')), expected=h(continuity.get('expected')),
             continuity=h(CONTINUITY.get(continuity.get('status'))), distance=h(continuity.get('distance')),
             count=h(item['count']), export_time=h(item.get('export_time')), events=events, records=records,
             alert=f'<p class="alert">{h(item["error"])}</p>' if 'error' in item else '', raw=raw)
    return page(capture['name'], '消息证据', body)


def explain(event):
    if 'affected' in event:
        return '撤回编号 ' + (', '.join(map(str, event['affected'])) or '无活动定义')
    if 'payload_bytes' in event:
        return f"{event['payload_bytes']} 字节，记录数未知"
    if 'fields' in event:
        fields = ', '.join(f"{field['enterprise']}:{field['element']}/{field['size']}" for field in event['fields'])
        return f"定义消息 {event['defined_at']}，作用域字段 {event['scope']}。{fields}"
    if 'ingress' in event:
        return f"入口 {event['ingress']}，偏移 {event['offset']}，倍率 {event['rate'] or '已清除'}"
    return f"偏移 {event['offset']}"
