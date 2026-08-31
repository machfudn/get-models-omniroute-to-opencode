# sync-omniroute-to-opencode

Sync the model list from [OmniRoute](https://github.com/danielmiessler/OmniRoute) into your [opencode](https://opencode.ai) configuration automatically.

No more copy-pasting model IDs one by one. Run one script and `opencode.json` instantly contains every model available in OmniRoute.

## Features

- Pulls the model list directly from OmniRoute's `/v1/models` endpoint.
- Authenticates with your OmniRoute API key (loaded from `.env`).
- Writes the result to `~/.config/opencode/opencode.json` without touching other providers.
- Updates only the `provider.omniroute.models` block — your other config stays intact.
- Preserves your existing `provider.omniroute.options` (baseURL and apiKey); the apiKey is never overwritten with a placeholder.
- Zero extra dependencies — uses only the Python standard library.

## Requirements

- Python 3.7+
- OmniRoute running on `http://localhost:20128`
- A valid OmniRoute API key (`OMNIROUTE_API_KEY`) — see `omniroute keys`
- opencode installed with an existing `~/.config/opencode/opencode.json`

## Installation

```bash
git clone https://github.com/machfudin/sync-omniroute-to-opencode.git
cd sync-omniroute-to-opencode
cp .env.example .env
# then edit .env and set OMNIROUTE_API_KEY to your real key
```

> `.env` is gitignored so your secret is never committed. `.env.example` is the safe template you check in.

## Usage

```bash
python sync_omniroute.py
```

Expected output:

```
[+] Fetching models from OmniRoute at http://localhost:20128/v1/models...
[OK] Done! 1846 OmniRoute models synced to:
    /home/user/.config/opencode/opencode.json
```

If the API key is missing or wrong, the script exits with an authentication error instead:

```
[!] Failed to fetch models: HTTP 401
    Check that OMNIROUTE_API_KEY is set (in .env) and OmniRoute is running on port 20128.
```

## Configuration

### Environment variables (`.env`)

| Variable           | Required | Description                                                  |
| ------------------ | -------- | ------------------------------------------------------------ |
| `OMNIROUTE_API_KEY`| yes      | OmniRoute server API key, sent as `Authorization: Bearer`.   |

### Script variables (top of `sync_omniroute.py`)

| Variable        | Default                            | Description                          |
| --------------- | ---------------------------------- | ------------------------------------ |
| `PORT`          | `20128`                            | Port where OmniRoute is running      |
| `OMNIROUTE_URL` | `http://localhost:{PORT}`           | Base URL of OmniRoute                |
| `CONFIG_PATH`   | `~/.config/opencode/opencode.json` | Path to your opencode config file    |

If `OMNIROUTE_API_KEY` is not set in the environment, the script falls back to the `apiKey` already stored in your opencode config so an existing setup keeps working.

## How It Works

1. The script loads `.env` (if present) into the environment, then reads `OMNIROUTE_API_KEY`.
2. It calls `GET /v1/models` on OmniRoute with an `Authorization: Bearer <key>` header.
3. Each model is turned into an `{"name": "<id>"}` entry under `provider.omniroute.models`.
4. The existing `opencode.json` is read, the `omniroute` options (baseURL/apiKey) are preserved, the `models` block is refreshed, and the file is written back.

## License

MIT
