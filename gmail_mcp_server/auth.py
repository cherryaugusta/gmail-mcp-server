from __future__ import annotations

import logging
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import Resource, build

from gmail_mcp_server.config import (
    GMAIL_USER_ID,
    GOOGLE_CLIENT_SECRET_PATH,
    GOOGLE_TOKEN_PATH,
    SCOPES,
)

logger = logging.getLogger(__name__)


def _ensure_parent_dir(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def get_credentials(interactive: bool = False) -> Credentials:
    """
    Load Gmail OAuth credentials.

    Behavior:
    - If token.json exists and is valid, use it.
    - If expired and refreshable, refresh it.
    - If missing/invalid and interactive=True, launch browser auth.
    - If missing/invalid and interactive=False, raise a clear error.
    """
    creds: Credentials | None = None

    if GOOGLE_TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(GOOGLE_TOKEN_PATH), SCOPES)

    if creds and creds.valid:
        return creds

    if creds and creds.expired and creds.refresh_token:
        logger.info("Refreshing expired Gmail OAuth token.")
        creds.refresh(Request())
        _ensure_parent_dir(GOOGLE_TOKEN_PATH)
        GOOGLE_TOKEN_PATH.write_text(creds.to_json(), encoding="utf-8")
        return creds

    if not interactive:
        raise RuntimeError(
            "No valid Gmail OAuth token found. Run 'python .\\authenticate.py' first."
        )

    if not GOOGLE_CLIENT_SECRET_PATH.exists():
        raise FileNotFoundError(
            f"Google OAuth client credentials not found at: {GOOGLE_CLIENT_SECRET_PATH}"
        )

    logger.info("Starting interactive Gmail OAuth flow.")
    flow = InstalledAppFlow.from_client_secrets_file(
        str(GOOGLE_CLIENT_SECRET_PATH),
        SCOPES,
    )
    creds = flow.run_local_server(port=0)

    _ensure_parent_dir(GOOGLE_TOKEN_PATH)
    GOOGLE_TOKEN_PATH.write_text(creds.to_json(), encoding="utf-8")
    logger.info("Saved Gmail OAuth token to %s", GOOGLE_TOKEN_PATH)
    return creds


def get_gmail_service(interactive: bool = False) -> Resource:
    creds = get_credentials(interactive=interactive)
    return build("gmail", "v1", credentials=creds, cache_discovery=False)


def get_gmail_user_id() -> str:
    return GMAIL_USER_ID
