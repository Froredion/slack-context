"""Scenario clock: a plain-HTTP relay to the Anthropic API that sets today's date.

Claude Code tells the model "Today's date is YYYY-MM-DD." from the real clock, so
a case written against a calendar ("Thursday", "before the 1st") would mean
different things on different days. The agent's `claude` process talks to this
relay (ANTHROPIC_BASE_URL=http://127.0.0.1:PORT, see tools/agents.py), and the
relay rewrites that line to the case's `today` (env SCENARIO_DATE) before
forwarding over HTTPS. That line is the only date in Claude Code's requests
(checked on 2.1.333, default and custom system prompt).

Faking the OS clock instead doesn't work: `claude` hangs at startup under
libfaketime, even with no offset.

  SCENARIO_DATE=2026-11-30 python3 relay.py 8099 /logs/agent/relay.log
"""
from __future__ import annotations

import http.client
import os
import re
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

UPSTREAM = "api.anthropic.com"
DATE_LINE = re.compile(rb"(Today's date is (?:now )?)\d{4}-\d{2}-\d{2}")
HOP = {"connection", "keep-alive", "transfer-encoding", "te", "trailer", "upgrade",
       "proxy-authorization", "proxy-authenticate", "host", "content-length"}


def rewrite(body: bytes, date: str) -> tuple[bytes, int]:
    return DATE_LINE.subn(rb"\g<1>" + date.encode(), body)


class Relay(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    date = ""
    log_path = ""
    lock = threading.Lock()

    def log_message(self, *a):
        pass

    def _note(self, line: str) -> None:
        if self.log_path:
            with self.lock, open(self.log_path, "a") as f:
                f.write(line + "\n")

    def _go(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n) if n else None
        if body:
            body, hits = rewrite(body, self.date)
            if hits:
                self._note(f"rewrote date -> {self.date} ({hits}x) {self.command} {self.path}")
        hdrs = {k: v for k, v in self.headers.items() if k.lower() not in HOP}
        up = http.client.HTTPSConnection(UPSTREAM, timeout=600)
        up.request(self.command, self.path, body=body, headers=hdrs)
        r = up.getresponse()
        self.send_response(r.status, r.reason)
        for k, v in r.getheaders():
            if k.lower() not in HOP:
                self.send_header(k, v)
        self.send_header("Connection", "close")
        self.end_headers()
        while chunk := r.read1(65536):  # stream (SSE) through as it arrives
            self.wfile.write(chunk)
            self.wfile.flush()
        self.close_connection = True
        up.close()

    do_GET = do_POST = do_PUT = do_DELETE = do_PATCH = do_HEAD = _go


def main() -> None:
    date = os.environ.get("SCENARIO_DATE", "")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        sys.exit(f"relay: SCENARIO_DATE must be YYYY-MM-DD, got {date!r}")
    Relay.date = date
    Relay.log_path = sys.argv[2] if len(sys.argv) > 2 else ""
    ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), Relay).serve_forever()


if __name__ == "__main__":
    main()
