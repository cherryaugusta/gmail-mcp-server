# Gmail MCP Server

A local Windows-first Python MCP server for Gmail that reads unread emails and creates correctly threaded Gmail draft replies.

---

## Summary

This project implements a local Python MCP server for Gmail and includes Claude Desktop-compatible configuration for local stdio integration on Windows.

It exposes two focused tools:

- `get_unread_emails`
- `create_draft_reply`

The server uses:

- Python 3.11
- the official MCP Python SDK with FastMCP
- Gmail API
- Google OAuth 2.0 Desktop App credentials
- local stdio MCP transport
- Claude Desktop-compatible configuration on Windows

> Note  
> The local server, Gmail OAuth flow, smoke test, manual stdio startup, Claude Desktop config presence, and Claude log launch attempt are fully verifiable on a Free plan. Claude Desktop in-chat MCP tool execution may require a higher Claude plan, so this repository treats Claude Desktop as a configuration target rather than a required runtime verification target on Free.

---

## Features

- Read unread Gmail emails from the authenticated mailbox
- Return:
  - sender
  - subject
  - snippet
  - plain-text body text
  - Gmail message ID
  - Gmail thread ID
- Create Gmail draft replies
- Preserve Gmail threading using:
  - `threadId`
  - `In-Reply-To`
  - `References`
  - matching subject
- Run locally on Windows with Python 3.11
- Provide Claude Desktop-compatible MCP over stdio configuration on Windows
- Keep secrets and tokens out of Git

---

## Architecture overview

### Stack

- Python 3.11
- MCP Python SDK with FastMCP
- Gmail API
- Google OAuth 2.0 Desktop App credentials
- local stdio MCP server
- Claude Desktop-compatible local configuration

### Runtime flow

1. The local Python MCP server exposes Gmail operations as MCP tools.
2. The Gmail client loads or refreshes local OAuth credentials.
3. The server calls Gmail API endpoints on behalf of the authenticated user.
4. The server can be run and verified directly from PowerShell.
5. Claude Desktop can be configured to launch the server through `claude_desktop_config.json`.

### Gmail threading model

To keep a reply draft attached to the correct Gmail conversation, the implementation uses:

- the source email's `threadId`
- the source email's RFC `Message-ID`
- `In-Reply-To`
- `References`
- the original subject

---

## Project structure

```text
gmail-mcp-server/
├── .env
├── .env.example
├── .gitignore
├── authenticate.py
├── LICENSE
├── README.md
├── requirements.txt
├── run_server.py
├── smoke_test.py
├── pyproject.toml
├── gmail_mcp_server/
│   ├── __init__.py
│   ├── auth.py
│   ├── config.py
│   ├── gmail_client.py
│   └── server.py
├── secrets/
│   ├── credentials.json
│   └── token.json
└── docs/
    └── screenshots/
        ├── 01-vscode-project-structure.png
        ├── 02-terminal-dependency-install.png
        ├── 03-google-cloud-gmail-api-enabled.png
        ├── 04-google-oauth-client-config.png
        ├── 05-claude-desktop-config.png
        ├── 06-mcp-server-running.png
        ├── 07-smoke-test-success.png
        ├── 08-claude-log-launch-attempt.png
        ├── 09-token-json-created.png
        ├── 10-github-repo-main-page.png
        └── 11-github-readme-rendered.png
````

---

## Prerequisites

You need:

* Windows
* Python 3.11
* Git
* Visual Studio Code
* Claude Desktop
* a Gmail account
* a Google Cloud project
* Gmail API enabled in that project
* an OAuth consent screen configured
* OAuth 2.0 Desktop App credentials downloaded as JSON

---

## Setup

All PowerShell commands below run from:

```powershell
D:\Projects\gmail-mcp-server
```

### 1. Create and activate the virtual environment

```powershell
Set-Location D:\Projects\gmail-mcp-server
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
Set-Location D:\Projects\gmail-mcp-server
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
```

### 3. Create the runtime environment file

```powershell
Set-Location D:\Projects\gmail-mcp-server
Copy-Item .env.example .env -Force
```

---

## Environment variables

`.env.example`

```env
GOOGLE_CLIENT_SECRET_PATH=D:\Projects\gmail-mcp-server\secrets\credentials.json
GOOGLE_TOKEN_PATH=D:\Projects\gmail-mcp-server\secrets\token.json
GMAIL_USER_ID=me
DEFAULT_UNREAD_LIMIT=10
LOG_LEVEL=INFO
```

---

## Gmail API setup summary

1. Create a Google Cloud project named `gmail-mcp-server`
2. Enable the Gmail API
3. Configure the OAuth consent screen
4. Add these scopes:

   * `https://www.googleapis.com/auth/gmail.readonly`
   * `https://www.googleapis.com/auth/gmail.compose`
5. Create an OAuth client with:

   * Application type: `Desktop app`
   * Name: `gmail-mcp-server-desktop`
6. Save the downloaded JSON as:

```powershell
D:\Projects\gmail-mcp-server\secrets\credentials.json
```

Important note: if the OAuth app is still in Testing with an External user type, refresh tokens can expire after several days. If that happens, delete `secrets\token.json` and authenticate again.

---

## Authenticate with Gmail

```powershell
Set-Location D:\Projects\gmail-mcp-server
.\.venv\Scripts\Activate.ps1
python .\authenticate.py
```

What happens:

* a browser window opens
* you sign in to Gmail
* you approve the requested scopes
* the token is stored at `D:\Projects\gmail-mcp-server\secrets\token.json`

Do not press Ctrl + C during the normal browser OAuth flow. Press Ctrl + C only if it is clearly stuck and no browser window appears.

---

## Local verification

### Verify OAuth token creation

```powershell
Test-Path D:\Projects\gmail-mcp-server\secrets\token.json
```

Expected result:

```powershell
True
```

### Verify unread retrieval through Python

```powershell
Set-Location D:\Projects\gmail-mcp-server
.\.venv\Scripts\Activate.ps1
python .\smoke_test.py
```

Expected result:

* valid JSON output
* `count`
* `emails`
* each email object includes:

  * `message_id`
  * `thread_id`
  * `sender`
  * `subject`
  * `snippet`
  * `body_text`

### Verify manual MCP server startup

```powershell
Set-Location D:\Projects\gmail-mcp-server
.\.venv\Scripts\Activate.ps1
python .\run_server.py
```

Expected result:

* startup log appears
* no immediate traceback
* the process blocks

This is a blocking stdio MCP server.

After confirming it has started normally, press:

```text
Ctrl + C
```

to stop it.

---

## Claude Desktop configuration

On Windows, the Claude Desktop config file is:

```powershell
$env:APPDATA\Claude\claude_desktop_config.json
```

Example config block:

```json
{
  "mcpServers": {
    "gmail-mcp-server": {
      "command": "D:\\Projects\\gmail-mcp-server\\.venv\\Scripts\\python.exe",
      "args": [
        "D:\\Projects\\gmail-mcp-server\\run_server.py"
      ],
      "env": {
        "PYTHONUNBUFFERED": "1"
      }
    }
  }
}
```

Important: if your existing config already contains a `preferences` block, keep it. Do not remove it.

After saving the config:

1. fully quit Claude Desktop
2. reopen Claude Desktop

### Free-plan verification model

On a Free Claude plan, this repository treats Claude Desktop as a configuration target, not a required end-to-end runtime verifier.

Successful verification on Free is:

* Gmail OAuth succeeds
* `smoke_test.py` succeeds
* `run_server.py` starts successfully over stdio
* Claude config file is present and valid
* Claude `main.log` shows launch attempt for `gmail-mcp-server`

If Claude still cannot execute MCP tools in chat on Free, that is treated as a client-plan limitation rather than a server implementation failure.

---

## Evidence to verify Claude config pickup

```powershell
Get-Content "$env:APPDATA\Claude\logs\main.log" -Tail 120
Select-String -Path "$env:APPDATA\Claude\logs\main.log" -Pattern "gmail-mcp-server","Launching MCP Server"
```

Expected log evidence includes:

* `MCP Server connection requested for: gmail-mcp-server`
* `Launching MCP Server: gmail-mcp-server`

---

## MCP tools

### `get_unread_emails(limit: int = 10)`

Returns unread Gmail emails.

Returned fields:

* `message_id`
* `thread_id`
* `sender`
* `subject`
* `snippet`
* `body_text`
* `internal_date`

### `create_draft_reply(reply_body: str, original_message_id: str | None = None, thread_id: str | None = None)`

Creates a correctly threaded Gmail draft reply.

Provide either:

* `original_message_id`
* `thread_id`

Returned fields:

* `status`
* `draft_id`
* `draft_message_id`
* `thread_id`
* `reply_to`
* `subject`
* `source_message_id`
* `in_reply_to`
* `references`

---

## Screenshots

Store screenshots in:

```text
docs/screenshots/
```

Expected screenshot set:

* `01-vscode-project-structure.png`
* `02-terminal-dependency-install.png`
* `03-google-cloud-gmail-api-enabled.png`
* `04-google-oauth-client-config.png`
* `05-claude-desktop-config.png`
* `06-mcp-server-running.png`
* `07-smoke-test-success.png`
* `08-claude-log-launch-attempt.png`
* `09-token-json-created.png`
* `10-github-repo-main-page.png`
* `11-github-readme-rendered.png`

Do not use these obsolete screenshots:

* `07-claude-read-unread-emails.png`
* `08-claude-create-draft-reply.png`
* `09-gmail-threaded-draft.png`

Before committing screenshots, redact anything sensitive.

---

## Troubleshooting

### Claude Desktop does not detect the server

Check:

* `%APPDATA%\Claude\claude_desktop_config.json`
* JSON syntax
* Python executable path
* `run_server.py` path

Then fully quit Claude Desktop and reopen it.

### JSON parse error or BOM issue

If Claude reports config parse issues, rewrite the file as UTF-8 without BOM.

### `spawn ... ENOENT`

This usually means the configured executable path is wrong.

Verify:

```powershell
Test-Path D:\Projects\gmail-mcp-server\.venv\Scripts\python.exe
Test-Path D:\Projects\gmail-mcp-server\run_server.py
```

### OAuth token missing

```powershell
Set-Location D:\Projects\gmail-mcp-server
.\.venv\Scripts\Activate.ps1
python .\authenticate.py
```

### Scope changes are not taking effect

```powershell
Remove-Item D:\Projects\gmail-mcp-server\secrets\token.json -Force
Set-Location D:\Projects\gmail-mcp-server
.\.venv\Scripts\Activate.ps1
python .\authenticate.py
```

### Module import error

```powershell
Set-Location D:\Projects\gmail-mcp-server
.\.venv\Scripts\Activate.ps1
pip install -e .
```

### Claude Free plan cannot execute tools in chat

If:

* config is valid
* `main.log` shows launch attempt
* `smoke_test.py` succeeds
* `run_server.py` starts successfully

but Claude still cannot use the tools in chat, treat that as a plan limitation rather than a project failure.

---

## Git and GitHub

### Initialize Git

```powershell
Set-Location D:\Projects\gmail-mcp-server
git init
git branch -M main
git status
```

### Before committing

Confirm these are not tracked:

* `.env`
* `secrets\credentials.json`
* `secrets\token.json`
* `.venv\`

### First commit

```powershell
Set-Location D:\Projects\gmail-mcp-server
git add .
git status
git commit -m "Create initial Git baseline and Free-plan verification docs"
```

### Push to GitHub

After creating the empty GitHub repository:

```powershell
Set-Location D:\Projects\gmail-mcp-server
$RepoUrl = Read-Host "Paste the HTTPS URL of the empty GitHub repository"
git remote add origin $RepoUrl
git push -u origin main
```

---

## Security notes

* Never commit `.env`
* Never commit `secrets/credentials.json`
* Never commit `secrets/token.json`
* Never publish token contents or credential contents in screenshots
* Redact private email subjects, bodies, addresses, or local machine details where needed

---

## License

This project is licensed under the MIT License.

See `LICENSE` for the full text.
