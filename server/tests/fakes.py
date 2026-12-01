"""Test doubles for the deploy/monitor flows: paramiko-like SSH and a
pymysql-compatible SQLite wrapper so no infrastructure is needed."""
import io
import sqlite3


class _Stream:
    def __init__(self, payload: bytes):
        self._buf = io.BytesIO(payload)

    def read(self, *args):
        return self._buf.read(*args)


class FakeSSH:
    """paramiko SSHClient stand-in: records commands, returns canned output."""

    def __init__(self, responses=None):
        self.commands = []
        self._responses = dict(responses or {})

    def exec_command(self, command):
        self.commands.append(command)
        out = self._responses.get(command, "")
        if isinstance(out, str):
            out = out.encode("utf-8")
        return _Stream(b""), _Stream(out), _Stream(b"")


class _Cursor:
    def __init__(self, cur):
        self._cur = cur

    def execute(self, sql, params=()):
        return self._cur.execute(sql.replace("%s", "?"), params)

    def fetchone(self):
        return self._cur.fetchone()

    def fetchall(self):
        return self._cur.fetchall()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self._cur.close()
        return False


class SqliteCompatConnection:
    """sqlite3 wrapper exposing the pymysql surface storage.py uses (%s
    placeholders, ping(), cursor() as context manager) with the two
    metric tables pre-created."""

    def __init__(self, path=":memory:"):
        self._conn = sqlite3.connect(path)
        cur = self._conn.cursor()
        cur.execute(
            "CREATE TABLE IF NOT EXISTS performance_metric_spsa ("
            "bench_config TEXT, succ TEXT, fail TEXT, send_rate TEXT, "
            "max_latency TEXT, min_latency TEXT, avg_latency TEXT, "
            "throughput TEXT, id TEXT, config_id TEXT)")
        cur.execute(
            "CREATE TABLE IF NOT EXISTS resource_monitor_spsa ("
            "metric TEXT, prometheus_query TEXT, name TEXT, value TEXT, "
            "performance_id TEXT)")
        self._conn.commit()

    def cursor(self):
        return _Cursor(self._conn.cursor())

    def ping(self, reconnect=False):
        return None

    def commit(self):
        self._conn.commit()

    def execute(self, sql, params=()):
        cur = self.cursor()
        cur.execute(sql, params)
        return cur
