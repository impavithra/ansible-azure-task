#!/usr/bin/env python3
"""
Requirement 3 starter application.

Standard library only - no pip install is required on the target VM, so your
Ansible role can stay focused on package state, templated systemd units,
handlers and idempotency.

Environment:
    APP_PORT    listen port (default 8080)
    APP_BANNER  string returned by /
    APP_SECRET  reported as present/absent only; never echoed
"""
import os
import signal
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("APP_PORT", "8080"))
BANNER = os.environ.get("APP_BANNER", "assessment-app")


class Handler(BaseHTTPRequestHandler):
    server_version = "assessapp/1.0"

    def do_GET(self):  # noqa: N802  (stdlib naming)
        if self.path.startswith("/healthz"):
            body = b"ok"
        else:
            has_secret = "yes" if os.environ.get("APP_SECRET") else "no"
            body = f"{BANNER} secret_loaded={has_secret}\n".encode()

        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        # Keep the journal readable; systemd captures stdout.
        sys.stdout.write("%s - %s\n" % (self.address_string(), fmt % args))
        sys.stdout.flush()


def shutdown(signum, _frame):
    """Exit cleanly so systemd restarts are fast and predictable."""
    sys.stdout.write(f"received signal {signum}, shutting down\n")
    sys.stdout.flush()
    sys.exit(0)


def main():
    signal.signal(signal.SIGTERM, shutdown)
    signal.signal(signal.SIGINT, shutdown)

    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    sys.stdout.write(f"{BANNER} listening on 0.0.0.0:{PORT}\n")
    sys.stdout.flush()
    server.serve_forever()


if __name__ == "__main__":
    main()

