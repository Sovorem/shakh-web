"""Background workers: the live-event generator and the internet-egress probe."""

from __future__ import annotations

import random
import threading
import time
from urllib.request import Request, urlopen

from shakh import strings as S
from shakh.store import EventStore

ROW_FORMAT = "{event} — {who}"


def random_event() -> str:
    return ROW_FORMAT.format(event=random.choice(S.EVENTS), who=random.choice(S.WHO))


class EgressProbe:
    """HEADs a public URL every few seconds so the page can show whether the
    instance can reach the internet at all (NAT / route-table lessons)."""

    def __init__(self, url: str, timeout: float) -> None:
        self._url, self._timeout = url, timeout
        self._lock = threading.Lock()
        self._ok: bool | None = None
        self._error: str | None = None
        self._checked_at: str | None = None

    def snapshot(self) -> tuple[bool | None, str | None, str | None]:
        with self._lock:
            return self._ok, self._error, self._checked_at

    def check(self) -> None:
        stamp = time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())
        try:
            with urlopen(Request(self._url, method="HEAD"), timeout=self._timeout) as resp:
                status = int(getattr(resp, "status", None) or resp.getcode())
            ok, err = 200 <= status < 400, None if 200 <= status < 400 else f"HTTP {status}"
        except Exception as exc:  # noqa: BLE001
            ok, err = False, repr(exc)
        with self._lock:
            self._ok, self._error, self._checked_at = ok, err, stamp


def start_workers(store: EventStore, probe: EgressProbe, insert_every: float, probe_every: float) -> None:
    def writer() -> None:
        while True:
            store.add(random_event())
            time.sleep(insert_every)

    def prober() -> None:
        while True:
            probe.check()
            time.sleep(probe_every)

    if store is not None:
        threading.Thread(target=writer, daemon=True, name="shakh-feed").start()
    threading.Thread(target=prober, daemon=True, name="shakh-egress").start()
