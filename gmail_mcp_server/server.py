from __future__ import annotations

import logging

from mcp.server.fastmcp import FastMCP

from gmail_mcp_server.config import DEFAULT_UNREAD_LIMIT, configure_logging
from gmail_mcp_server.gmail_client import (
    create_draft_reply as gmail_create_draft_reply,
    get_unread_emails as gmail_get_unread_emails,
)

configure_logging()
logger = logging.getLogger(__name__)

mcp = FastMCP("gmail-mcp-server")


@mcp.tool()
def get_unread_emails(limit: int = DEFAULT_UNREAD_LIMIT) -> dict:
    """
    Return unread Gmail emails.

    Args:
        limit: Maximum number of unread emails to return.
    """
    logger.info("MCP tool call: get_unread_emails(limit=%s)", limit)
    return gmail_get_unread_emails(limit=limit)


@mcp.tool()
def create_draft_reply(
    reply_body: str,
    original_message_id: str | None = None,
    thread_id: str | None = None,
) -> dict:
    """
    Create a correctly threaded Gmail draft reply.

    Provide either:
    - original_message_id, or
    - thread_id

    Args:
        reply_body: Plain-text reply content.
        original_message_id: Gmail message ID to reply to.
        thread_id: Gmail thread ID whose latest message should be replied to.
    """
    logger.info(
        "MCP tool call: create_draft_reply(original_message_id=%s, thread_id=%s)",
        original_message_id,
        thread_id,
    )
    return gmail_create_draft_reply(
        reply_body=reply_body,
        original_message_id=original_message_id,
        thread_id=thread_id,
    )


def main() -> None:
    logger.info("Starting gmail-mcp-server over stdio transport.")
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
