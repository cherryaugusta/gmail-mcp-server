from gmail_mcp_server.auth import get_credentials
from gmail_mcp_server.config import GOOGLE_TOKEN_PATH, configure_logging


def main() -> None:
    configure_logging()
    get_credentials(interactive=True)
    print(f"Authentication completed successfully. Token saved to: {GOOGLE_TOKEN_PATH}")


if __name__ == "__main__":
    main()
