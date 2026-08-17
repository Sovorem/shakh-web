"""Postgres-backed event log. Every call opens a short-lived connection so a
DB that comes and goes (RDS restarts, security-group edits mid-lesson) never
wedges the server."""

from __future__ import annotations

import threading

import psycopg

from shakh import strings as S

TABLE = "iradardzutyunner"

_SCHEMA = f"""
create table if not exists {TABLE} (
    id          bigserial primary key,
    created_at  timestamptz not null default now(),
    text        text not null
);
"""


class EventStore:
    def __init__(self, database_url: str) -> None:
        self._url = database_url
        self._lock = threading.Lock()
        self._ready = False
        self._connected = False
        self._error: str | None = None

    # ── state (read from the request thread, written from the writer thread) ──
    @property
    def connected(self) -> bool:
        with self._lock:
            return self._connected

    @property
    def last_error(self) -> str | None:
        with self._lock:
            return self._error

    def _mark(self, connected: bool, error: str | None) -> None:
        with self._lock:
            self._connected = connected
            self._error = error

    # ── operations ─────────────────────────────────────────────────────────
    def _conn(self) -> psycopg.Connection:
        return psycopg.connect(self._url, autocommit=True, connect_timeout=5)

    def ensure_table(self) -> bool:
        if not self._url:
            return False
        try:
            with self._conn() as conn:
                conn.execute(_SCHEMA)
            self._ready = True
            self._mark(True, None)
            print(S.LOG_DB_OK)
        except Exception as exc:  # noqa: BLE001
            self._ready = False
            self._mark(False, f"DB init failed: {exc!r}")
            print(self.last_error)
        return self._ready

    def add(self, text: str) -> None:
        if not self._url or (not self._ready and not self.ensure_table()):
            return
        try:
            with self._conn() as conn:
                conn.execute(f"insert into {TABLE} (text) values (%s)", (text,))
            self._mark(True, None)
            print(f"DB insert ok: {text}")
        except Exception as exc:  # noqa: BLE001
            self._mark(False, f"DB insert failed: {exc!r}")
            print(self.last_error)

    def latest(self, limit: int) -> list[tuple[str, str]]:
        if not self._url or (not self._ready and not self.ensure_table()):
            return []
        try:
            with self._conn() as conn:
                rows = conn.execute(
                    f"select to_char(created_at, 'YYYY-MM-DD HH24:MI:SS TZ'), text "
                    f"from {TABLE} order by id desc limit %s",
                    (limit,),
                ).fetchall()
            self._mark(True, None)
            return [(str(r[0]), str(r[1])) for r in rows]
        except Exception as exc:  # noqa: BLE001
            self._mark(False, f"DB fetch failed: {exc!r}")
            return []
