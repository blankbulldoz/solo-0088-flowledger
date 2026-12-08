import csv
from io import StringIO


COLUMNS = ('session', 'domain', 'ingress', 'source', 'destination', 'sport', 'dport', 'protocol',
           'start', 'end', 'octets', 'packets', 'message', 'set_offset', 'offset', 'template',
           'revision', 'defined_at')


def serialize(sheet):
    stream = StringIO(newline='')
    writer = csv.writer(stream)
    writer.writerow((*COLUMNS, 'sampling_rate', 'sampling_message', 'sampling_offset',
                     'estimated_octets', 'estimated_packets'))
    for row in sheet['rows']:
        rule = row['sampling'] or {}
        rate = rule.get('rate')
        writer.writerow([*(row[key] for key in COLUMNS), rate, rule.get('message'), rule.get('offset'),
                         None if rate is None else rate * row['octets'],
                         None if rate is None else rate * row['packets']])
    return stream.getvalue()
