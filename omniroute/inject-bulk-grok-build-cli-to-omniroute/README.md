# OmniRoute Bulk Grok CLI Account Injector

Import multiple Grok CLI OAuth accounts into OmniRoute's local SQLite database.

This utility reads Grok account JSON blocks from `grok_accounts.txt` and upserts them into OmniRoute as `grok-cli` OAuth provider connections. It is useful when you already have Grok CLI account tokens and want OmniRoute to use them without manually adding each account.

## Features

- Inserts or updates rows in OmniRoute's `provider_connections` table.
- Deduplicates accounts by `email`, matching OmniRoute's OAuth persistence behavior.
- Supports flat token JSON and nested `~/.grok/auth.json`-style entries.
- Calculates token expiry from `expiresAt`, JWT `exp`, or a 6-hour fallback.
- Encrypts tokens with OmniRoute-compatible AES-256-GCM when `STORAGE_ENCRYPTION_KEY` is available.
- Creates a timestamped backup before modifying `~/.omniroute/storage.sqlite`.

> [!IMPORTANT]
> `grok_accounts.txt` contains OAuth access tokens, refresh tokens, emails, and user IDs. Keep it local and never commit it.

## Requirements

- Python 3.7+
- OmniRoute already initialized locally
- OmniRoute database at `~/.omniroute/storage.sqlite`
- Optional: `cryptography` Python package if you want encrypted token storage
- Optional: `STORAGE_ENCRYPTION_KEY` in the environment or `~/.omniroute/.env`

## Setup

```bash
cp grok_accounts.txt.example grok_accounts.txt
```

Edit `grok_accounts.txt` and add your real Grok CLI account data.

Supported keys:

| Key | Description |
| --- | --- |
| `accessToken` / `access_token` / `key` | OAuth access token. Required. |
| `refreshToken` / `refresh_token` | OAuth refresh token. |
| `idToken` / `id_token` | Optional ID token. |
| `email` | Account email, used for deduplication. |
| `id` / `user_id` / `userId` | User ID. |
| `name` | Display name fallback. |
| `expiresAt` / `expires_at` | Expiry as epoch milliseconds, epoch seconds, or ISO timestamp. |

## Usage

Run with the default `grok_accounts.txt` file:

```bash
python inject_grok_omniroute.py
```

Or pass a custom account file:

```bash
python inject_grok_omniroute.py ./my-grok-accounts.txt
```

Use a custom OmniRoute database path:

```bash
OMNIROUTE_DB=/path/to/storage.sqlite python inject_grok_omniroute.py
```

Expected output:

```text
📦 Backup: /home/user/.omniroute/storage.sqlite.bak-20260905T120000Z

📊 Summary:
  ➕ Insert : 2
  🔄 Update : 1
  ⏭ Skip   : 0

🔍 Active grok-cli accounts in OmniRoute:
  • user@example.com (priority 1, expires 2026-09-05T18:00:00.000Z, id 1234abcd…)
```

## Encryption

If `STORAGE_ENCRYPTION_KEY` is available, tokens are stored using the same `enc:v1:` AES-256-GCM format used by OmniRoute.

If the key or `cryptography` package is missing, the script stores plaintext tokens. OmniRoute can still read them because non-`enc:v1:` values are passed through unchanged.

> [!WARNING]
> Plaintext token storage works, but encrypted storage is safer. Install `cryptography` and keep `STORAGE_ENCRYPTION_KEY` configured when possible.

## Files

| File | Purpose |
| --- | --- |
| `inject_grok_omniroute.py` | Main account import script. |
| `grok_accounts.txt.example` | Example account input format. |
| `grok_accounts.txt` | Local real account input, ignored by git. |
| `.gitignore` | Keeps secrets and generated files out of version control. |

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `OmniRoute database not found` | Start or initialize OmniRoute, or set `OMNIROUTE_DB`. |
| `account file not found` | Create `grok_accounts.txt` or pass a file path. |
| `No JSON blocks found` | Check that the file contains valid `{...}` JSON objects. |
| Accounts are skipped | Confirm each account has an access token under a supported key. |
