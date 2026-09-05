# OmniRoute Helpers

Local helper scripts for integrating [OmniRoute](https://github.com/danielmiessler/OmniRoute) with opencode and Grok CLI account data.

The scripts in this folder are intentionally small and direct. They automate two repetitive local setup tasks: syncing OmniRoute models into opencode and importing Grok CLI OAuth accounts into OmniRoute's SQLite database.

## Contents

| Folder | Description |
| --- | --- |
| [`get-models-omniroute-opencode/`](./get-models-omniroute-opencode/) | Fetches OmniRoute models from `/v1/models` and updates opencode config. |
| [`inject-bulk-grok-build-cli-to-omniroute/`](./inject-bulk-grok-build-cli-to-omniroute/) | Upserts Grok CLI OAuth accounts into OmniRoute's `provider_connections` table. |

## Prerequisites

- Python 3.7+
- OmniRoute running locally
- opencode installed, if using the model sync helper
- Access to OmniRoute's local config and database files

> [!WARNING]
> These utilities are designed for local, trusted environments. They can read API keys, OAuth tokens, and `~/.omniroute/storage.sqlite`. Do not commit real secrets or token files.

## Common Paths

| Path | Used For |
| --- | --- |
| `~/.omniroute/storage.sqlite` | OmniRoute SQLite database used by the Grok account injector. |
| `~/.omniroute/.env` | Optional source for `STORAGE_ENCRYPTION_KEY`. |
| `~/.config/opencode/opencode.json` | opencode configuration updated by the model sync helper. |

## Quick Usage

Sync OmniRoute models into opencode:

```bash
cd get-models-omniroute-opencode
cp .env.example .env
python sync_omniroute.py
```

Inject Grok CLI accounts into OmniRoute:

```bash
cd inject-bulk-grok-build-cli-to-omniroute
cp grok_accounts.txt.example grok_accounts.txt
python inject_grok_omniroute.py
```

## Security Defaults

- `.env` is ignored so real OmniRoute API keys stay local.
- `grok_accounts.txt` is ignored because it contains OAuth tokens.
- Python cache files and local database artifacts are ignored.
- The account injector creates a timestamped SQLite backup before modifying OmniRoute storage.
