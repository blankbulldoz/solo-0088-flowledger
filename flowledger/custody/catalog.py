import json
from .canonical import encode


class Missing(LookupError):
    pass


class Catalog:
    def __init__(self, db):
        self.db = db

    @staticmethod
    def insert_capture(conn, key, capture):
        conn.execute('INSERT OR IGNORE INTO capture VALUES (?, ?, ?)', (key, capture['name'], encode(capture)))

    def put_capture(self, key, capture):
        with self.db.connect() as conn:
            self.insert_capture(conn, key, capture)

    def put_receipt(self, key, capture_key, receipt):
        with self.db.connect() as conn:
            self.insert_capture(conn, capture_key, receipt['capture'])
            conn.execute('INSERT OR IGNORE INTO handoff VALUES (?, ?, ?)', (key, capture_key, encode(receipt)))

    def capture(self, key):
        with self.db.connect() as conn:
            row = conn.execute('SELECT contents FROM capture WHERE key = ?', (key,)).fetchone()
        if not row:
            raise Missing('录制不存在')
        return json.loads(row[0])

    def receipt(self, key):
        with self.db.connect() as conn:
            row = conn.execute('SELECT contents FROM handoff WHERE key = ?', (key,)).fetchone()
        if not row:
            raise Missing('交接件不存在')
        return json.loads(row[0])

    def index(self):
        with self.db.connect() as conn:
            items = conn.execute('SELECT key, name FROM capture ORDER BY name, key').fetchall()
        return [{'key': key, 'name': name} for key, name in items]
