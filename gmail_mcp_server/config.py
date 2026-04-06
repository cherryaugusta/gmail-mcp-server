from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.compose",
]

GOOGLE_CLIENT_SECRET_PATH = Path(
    os.getenv(
        "GOOGLE_CLIENT_SECRET_PATH",
        str(BASE_DIR / "secrets" / "credentials.json"),
    )
)

GOOGLE_TOKEN_PATH = Path(
    os.getenv(
        "GOOGLE_TOKEN_PATH",
        str(BASE_DIR / "secrets" / "token.json"),
    )
)

GMAIL_USER_ID = os.getenv("GMAIL_USER_ID", "me")
DEFAULT_UNREAD_LIMIT = int(os.getenv("DEFAULT_UNREAD_LIMIT", "10"))
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()


def configure_logging() -> None:
    """
    Configure logging safely for STDIO MCP servers.

    MCP over stdio must not write protocol-breaking output to stdout.
    Python logging defaults to stderr, which is safe here.
    """
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL, logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        stream=sys.stderr,
        force=True,
    )
