"""Shakh demo web app — entry point.

    uv sync
    uv run main.py

Reads its config from SSM Parameter Store first (/DATABASE_URL, /CHIEF_ARBITER)
and falls back to a local .env / environment when SSM is not reachable.
"""

import sys

from shakh.config import load_settings
from shakh.web import serve


def main() -> None:
    # the feed/log lines are the point of several lessons — never let them sit in a buffer
    sys.stdout.reconfigure(line_buffering=True)
    settings = load_settings()
    serve(settings)


if __name__ == "__main__":
    main()
