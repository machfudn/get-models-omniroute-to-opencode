# Config Utilities

A small collection of local configuration helpers for keeping OmniRoute and opencode in sync.

This workspace is organized as practical scripts rather than a packaged application. Each folder contains a focused utility, its own usage notes, and any example files needed to run it safely.

## What's Included

| Folder | Purpose |
| --- | --- |
| [`omniroute/`](./omniroute/) | OmniRoute-related utilities and documentation. |
| [`omniroute/get-models-omniroute-opencode/`](./omniroute/get-models-omniroute-opencode/) | Syncs the available OmniRoute model list into `~/.config/opencode/opencode.json`. |
| [`omniroute/inject-bulk-grok-build-cli-to-omniroute/`](./omniroute/inject-bulk-grok-build-cli-to-omniroute/) | Imports Grok CLI OAuth accounts into OmniRoute's local SQLite database. |

## Requirements

- Python 3.7+
- [OmniRoute](https://github.com/danielmiessler/OmniRoute) installed and configured locally
- [opencode](https://opencode.ai) installed, for the model sync helper
- A valid OmniRoute API key, for syncing models

> [!IMPORTANT]
> This repository is for local configuration automation. Some workflows touch credentials, OAuth tokens, and local SQLite databases. Keep real `.env` files, account dumps, and database backups out of version control.

## Quick Start

Use the README in the utility folder you need.

Sync OmniRoute models into opencode:

```bash
cd omniroute/get-models-omniroute-opencode
cp .env.example .env
python sync_omniroute.py
```

Inject Grok CLI accounts into OmniRoute:

```bash
cd omniroute/inject-bulk-grok-build-cli-to-omniroute
cp grok_accounts.txt.example grok_accounts.txt
python inject_grok_omniroute.py
```

## Project Structure

```text
.
├── README.md
└── omniroute/
    ├── README.md
    ├── get-models-omniroute-opencode/
    │   ├── README.md
    │   ├── sync_omniroute.py
    │   └── .env.example
    └── inject-bulk-grok-build-cli-to-omniroute/
        ├── README.md
        ├── inject_grok_omniroute.py
        └── grok_accounts.txt.example
```

## Safety Notes

- `.env` files are ignored and should contain real API keys only on your machine.
- `grok_accounts.txt` is ignored because it contains OAuth access and refresh tokens.
- The Grok injector creates a SQLite backup before writing to the OmniRoute database.
- Review generated changes to `~/.config/opencode/opencode.json` before relying on them in daily use.

## Utilities

### Sync OmniRoute Models To opencode

Fetches models from OmniRoute's OpenAI-compatible `/v1/models` endpoint and writes them to the `provider.omniroute.models` block in opencode config.

See [`omniroute/get-models-omniroute-opencode/README.md`](./omniroute/get-models-omniroute-opencode/README.md).

### Inject Grok CLI Accounts Into OmniRoute

Reads one or more Grok OAuth account JSON blocks and upserts them into OmniRoute's `provider_connections` table as `grok-cli` OAuth connections.

See [`omniroute/inject-bulk-grok-build-cli-to-omniroute/README.md`](./omniroute/inject-bulk-grok-build-cli-to-omniroute/README.md).
