from __future__ import annotations

import base64
import logging
import re
from email.message import EmailMessage
from html import unescape
from typing import Any

from gmail_mcp_server.auth import get_gmail_service, get_gmail_user_id
from gmail_mcp_server.config import DEFAULT_UNREAD_LIMIT

logger = logging.getLogger(__name__)


def _headers_to_dict(headers: list[dict[str, str]] | None) -> dict[str, str]:
    result: dict[str, str] = {}
    for header in headers or []:
        name = header.get("name", "")
        value = header.get("value", "")
        if name:
            result[name.lower()] = value
    return result


def _decode_body_data(data: str | None) -> str:
    if not data:
        return ""
    padding = "=" * (-len(data) % 4)
    decoded = base64.urlsafe_b64decode(data + padding)
    return decoded.decode("utf-8", errors="replace")


def _strip_html(html_text: str) -> str:
    text = html_text.replace("<br>", "\n").replace("<br/>", "\n").replace("<br />", "\n")
    replacements = {
        "<p>": "\n",
        "</p>": "\n",
        "<div>": "\n",
        "</div>": "\n",
        "<li>": "\n- ",
        "</li>": "",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    text = re.sub(r"<[^>]+>", "", text)
    return unescape(text).strip()


def _extract_text_from_payload(payload: dict[str, Any] | None) -> str:
    if not payload:
        return ""

    mime_type = payload.get("mimeType", "")
    body_data = payload.get("body", {}).get("data")
    parts = payload.get("parts", [])

    if mime_type == "text/plain" and body_data:
        return _decode_body_data(body_data)

    if mime_type == "text/html" and body_data:
        return _strip_html(_decode_body_data(body_data))

    for part in parts:
        part_mime = part.get("mimeType", "")
        part_body = part.get("body", {}).get("data")
        if part_mime == "text/plain" and part_body:
            return _decode_body_data(part_body)

    for part in parts:
        text = _extract_text_from_payload(part)
        if text:
            return text

    if body_data:
        return _decode_body_data(body_data)

    return ""


def _clean_subject(subject: str) -> str:
    return subject.strip() if subject else "(no subject)"


def _build_references(existing_references: str, message_id: str) -> str:
    tokens: list[str] = []
    for token in (existing_references or "").split():
        token = token.strip()
        if token and token not in tokens:
            tokens.append(token)

    if message_id and message_id not in tokens:
        tokens.append(message_id)

    return " ".join(tokens).strip()


def get_unread_emails(limit: int = DEFAULT_UNREAD_LIMIT) -> dict[str, Any]:
    if limit <= 0:
        raise ValueError("limit must be greater than 0")
    if limit > 100:
        raise ValueError("limit must be 100 or less")

    service = get_gmail_service(interactive=False)
    user_id = get_gmail_user_id()

    logger.info("Fetching up to %s unread Gmail messages.", limit)

    response = (
        service.users()
        .messages()
        .list(userId=user_id, q="is:unread -in:chats", maxResults=limit)
        .execute()
    )

    messages = response.get("messages", [])
    results: list[dict[str, Any]] = []

    for message_ref in messages:
        message_id = message_ref["id"]
        message = (
            service.users()
            .messages()
            .get(userId=user_id, id=message_id, format="full")
            .execute()
        )

        payload = message.get("payload", {})
        headers = _headers_to_dict(payload.get("headers", []))
        body_text = _extract_text_from_payload(payload)

        results.append(
            {
                "message_id": message.get("id"),
                "thread_id": message.get("threadId"),
                "sender": headers.get("from", ""),
                "subject": _clean_subject(headers.get("subject", "")),
                "snippet": message.get("snippet", ""),
                "body_text": body_text,
                "internal_date": message.get("internalDate"),
            }
        )

    return {
        "count": len(results),
        "emails": results,
    }


def _get_message_by_id(message_id: str) -> dict[str, Any]:
    service = get_gmail_service(interactive=False)
    user_id = get_gmail_user_id()
    return (
        service.users()
        .messages()
        .get(userId=user_id, id=message_id, format="full")
        .execute()
    )


def _get_latest_message_in_thread(thread_id: str) -> dict[str, Any]:
    service = get_gmail_service(interactive=False)
    user_id = get_gmail_user_id()

    thread = (
        service.users()
        .threads()
        .get(userId=user_id, id=thread_id, format="full")
        .execute()
    )

    messages = thread.get("messages", [])
    if not messages:
        raise ValueError(f"No messages found in thread {thread_id}")

    return messages[-1]


def create_draft_reply(
    reply_body: str,
    original_message_id: str | None = None,
    thread_id: str | None = None,
) -> dict[str, Any]:
    if not reply_body or not reply_body.strip():
        raise ValueError("reply_body must not be empty")

    if not original_message_id and not thread_id:
        raise ValueError("Provide either original_message_id or thread_id")

    service = get_gmail_service(interactive=False)
    user_id = get_gmail_user_id()

    target_message = (
        _get_message_by_id(original_message_id)
        if original_message_id
        else _get_latest_message_in_thread(thread_id or "")
    )

    payload = target_message.get("payload", {})
    headers = _headers_to_dict(payload.get("headers", []))

    target_thread_id = target_message.get("threadId")
    original_rfc_message_id = headers.get("message-id", "").strip()
    original_subject = _clean_subject(headers.get("subject", ""))
    reply_to = headers.get("reply-to") or headers.get("from", "")
    references = _build_references(headers.get("references", ""), original_rfc_message_id)

    if not target_thread_id:
        raise RuntimeError("Target Gmail message does not include a threadId")
    if not original_rfc_message_id:
        raise RuntimeError("Target Gmail message does not include a Message-ID header")
    if not reply_to:
        raise RuntimeError("Target Gmail message does not include a usable reply recipient")

    email_message = EmailMessage()
    email_message["To"] = reply_to
    email_message["Subject"] = original_subject
    email_message["In-Reply-To"] = original_rfc_message_id
    email_message["References"] = references
    email_message.set_content(reply_body.strip())

    raw_message = base64.urlsafe_b64encode(email_message.as_bytes()).decode("utf-8")

    draft_body = {
        "message": {
            "threadId": target_thread_id,
            "raw": raw_message,
        }
    }

    logger.info(
        "Creating Gmail draft reply for thread %s using source message %s",
        target_thread_id,
        target_message.get("id"),
    )

    draft = (
        service.users()
        .drafts()
        .create(userId=user_id, body=draft_body)
        .execute()
    )

    created_message = draft.get("message", {})

    return {
        "status": "draft_created",
        "draft_id": draft.get("id"),
        "draft_message_id": created_message.get("id"),
        "thread_id": created_message.get("threadId", target_thread_id),
        "reply_to": reply_to,
        "subject": original_subject,
        "source_message_id": target_message.get("id"),
        "in_reply_to": original_rfc_message_id,
        "references": references,
    }
