def select(flows, query):
    restrictions = [(key, query[key]) for key in ('session', 'domain', 'ingress') if key in query]
    peers = [query['peer_a'], query['peer_b']] if 'peer_a' in query else None
    for row in flows:
        if not query['from'] <= row['start'] < query['to']:
            continue
        if any(row[key] != value for key, value in restrictions):
            continue
        if peers is not None and sorted((row['source'], row['destination'])) != peers:
            continue
        yield row
