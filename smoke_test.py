import json

from gmail_mcp_server.config import configure_logging
from gmail_mcp_server.gmail_client import get_unread_emails


def main() -> None:
    configure_logging()
    result = get_unread_emails(limit=3)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
