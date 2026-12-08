from contextlib import closing, contextmanager
import sqlite3


SCHEMA = '''
CREATE TABLE IF NOT EXISTS capture (
    key TEXT PRIMARY KEY, name TEXT NOT NULL, contents TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS handoff (
    key TEXT PRIMARY KEY, capture_key TEXT NOT NULL REFERENCES capture(key), contents TEXT NOT NULL
);
'''


class Database:
    def __init__(self, path):
        self.path = path
        with self.connect() as conn:
            conn.executescript(SCHEMA)

    @contextmanager
    def connect(self):
        with closing(sqlite3.connect(self.path, timeout=5)) as conn:
            conn.execute('PRAGMA foreign_keys = ON')
            with conn:
                yield conn
