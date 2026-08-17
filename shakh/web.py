"""HTTP layer: one page, one health endpoint, stdlib only."""

from __future__ import annotations

import html
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from shakh import strings as S
from shakh.config import Settings
from shakh.feed import EgressProbe, start_workers
from shakh.store import EventStore

CSS = """
:root{--ink:#14161c;--paper:#f6f1e7;--card:#fff;--line:#e0d9cc;--ok:#1d7a4a;--bad:#a12727;--warn:#8a5a00}
*{box-sizing:border-box}body{margin:0;font-family:ui-sans-serif,system-ui,-apple-system,Segoe UI,Roboto,Arial;background:var(--paper);color:var(--ink)}
header{padding:20px 24px;border-bottom:2px solid var(--ink);background:#fff}
.wrap{max-width:820px;margin:0 auto}
h1{margin:0;font-size:26px;letter-spacing:.5px}h1 span{display:inline-block;width:14px;height:14px;background:var(--ink);margin-right:8px;transform:rotate(45deg)}
.tag{margin:4px 0 0;color:#5b5f6b;font-size:14px}.arbiter{margin:6px 0 0;font-size:14px;font-weight:600}
main{padding:24px}.card{background:var(--card);border:2px solid var(--ink);border-radius:12px;padding:16px;box-shadow:4px 4px 0 var(--ink)}
.badges{display:flex;gap:8px;flex-wrap:wrap}.badge{padding:4px 10px;border-radius:999px;font-size:12px;border:1px solid var(--line);background:#fafafa}
.ok{color:var(--ok);border-color:#bfe6cf;background:#eefaf2}.bad{color:var(--bad);border-color:#f2c1c1;background:#fdf1f1}.warn{color:var(--warn);border-color:#f0dfa8;background:#fff8e6}
.meta{color:#6b6f7b;font-size:12px;margin-top:8px}code{background:#f0ece3;padding:1px 6px;border-radius:6px}
ul{list-style:none;padding:0;margin:14px 0 0}li{border:1px solid var(--line);border-radius:10px;padding:10px 12px;margin-bottom:8px;background:#fff}
li b{font-weight:600}li .when{color:#6b6f7b;font-size:12px;margin-top:2px}
"""


def _badge(text: str, kind: str) -> str:
    return f'<span class="badge {kind}">{html.escape(text)}</span>'


def render(settings: Settings, rows: list[tuple[str, str]], db_connected: bool, db_error: str | None,
           egress: tuple[bool | None, str | None, str | None]) -> bytes:
    egress_ok, egress_err, egress_at = egress
    badges = [_badge(S.BADGE_DB_OK, "ok") if db_connected else _badge(S.BADGE_DB_BAD, "bad")]
    if egress_ok is True:
        badges.append(_badge(S.BADGE_EGRESS_OK, "ok"))
    elif egress_ok is False:
        badges.append(_badge(S.BADGE_EGRESS_BAD, "bad"))
    else:
        badges.append(_badge(S.BADGE_EGRESS_UNKNOWN, "warn"))

    items: list[str] = []
    if not db_connected:
        items.append(f"<li><b>{html.escape(S.EMPTY_NO_DB_TITLE)}</b><div class='when'>{html.escape(S.EMPTY_NO_DB_HINT)}</div></li>")
        if db_error:
            items.append(f"<li><b>DB error</b><div class='when'>{html.escape(db_error)}</div></li>")
    elif not rows:
        items.append(f"<li><b>{html.escape(S.EMPTY_NO_ROWS_TITLE)}</b><div class='when'>{html.escape(S.EMPTY_NO_ROWS_HINT)}</div></li>")
    else:
        for when, text in rows:
            items.append(f"<li><b>{html.escape(text)}</b><div class='when'>{html.escape(when)}</div></li>")

    arbiter = f"<p class='arbiter'>{html.escape(S.header_line(settings.arbiter))}</p>" if settings.arbiter else ""
    egress_line = f"egress target՝ <code>{html.escape(settings.egress_url)}</code> · {html.escape(egress_at or '—')}"
    if egress_err:
        egress_line += f" · {html.escape(egress_err)}"
    page = f"""<!doctype html>
<html lang="hy"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(S.APP_NAME)}</title><style>{CSS}</style></head>
<body><header><div class="wrap"><h1><span></span>{html.escape(S.APP_NAME)}</h1>
<p class="tag">{html.escape(S.TAGLINE)}</p>{arbiter}</div></header>
<main><div class="wrap"><div class="card">
<div class="badges">{''.join(badges)}</div>
<div class="meta">insert interval՝ <code>{settings.insert_interval:g}</code> վրկ · վերջին <code>{settings.max_rows}</code> · config՝ <code>{settings.source}</code></div>
<div class="meta">{egress_line}</div>
<ul>{''.join(items)}</ul>
</div></div></main></body></html>
"""
    return page.encode("utf-8")


def make_handler(settings: Settings, store: EventStore | None, probe: EgressProbe):
    class Handler(BaseHTTPRequestHandler):
        def _send(self, status: int, body: bytes, ctype: str) -> None:
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:  # noqa: N802 — http.server API
            path = self.path.split("?", 1)[0]
            if path == "/healthz":
                return self._send(200, b"ok", "text/plain; charset=utf-8")
            if path != "/":
                return self._send(404, b"not found", "text/plain; charset=utf-8")
            rows = store.latest(settings.max_rows) if store else []
            connected = bool(store) and store.connected
            body = render(settings, rows, connected, store.last_error if store else None, probe.snapshot())
            self._send(200, body, "text/html; charset=utf-8")

        def log_message(self, *_args) -> None:  # keep the terminal for the feed lines
            return

    return Handler


def serve(settings: Settings) -> None:
    store = EventStore(settings.database_url) if settings.db_enabled else None
    if store:
        store.ensure_table()
    probe = EgressProbe(settings.egress_url, settings.egress_timeout)
    probe.check()
    start_workers(store, probe, settings.insert_interval, settings.egress_interval)
    httpd = ThreadingHTTPServer((settings.host, settings.port), make_handler(settings, store, probe))
    print(S.log_listening(settings.host, settings.port), f"(db={'on' if store else 'off'})")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
