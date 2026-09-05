# Sync OmniRoute Models To opencode

Sync the model list from [OmniRoute](https://github.com/danielmiessler/OmniRoute) into your [opencode](https://opencode.ai) configuration automatically.

No more copy-pasting model IDs. Run one script and `~/.config/opencode/opencode.json` gets the current models exposed by OmniRoute.

## Features

- Fetches models from OmniRoute's `/v1/models` endpoint.
- Authenticates with `OMNIROUTE_API_KEY` from `.env` or the environment.
- Updates only `provider.omniroute.models` in opencode config.
- Preserves existing OmniRoute provider options, including `baseURL` and `apiKey`.
- Uses only the Python standard library.

## Requirements

- Python 3.7+
- OmniRoute running on `http://localhost:20128`
- A valid OmniRoute API key, usually from `omniroute keys`
- Existing opencode config at `~/.config/opencode/opencode.json`

## Setup

```bash
cp .env.example .env
```

Edit `.env` and set:

```env
OMNIROUTE_API_KEY=your_omniroute_api_key_here
```

> [!NOTE]
> `.env` is ignored by git. Keep real API keys there, and keep `.env.example` as the safe template.

## Usage

```bash
python sync_omniroute.py
```

Expected output:

```text
[+] Fetching models from OmniRoute at http://localhost:20128/v1/models...
[OK] Done! 1846 OmniRoute models synced to:
    /home/user/.config/opencode/opencode.json
```

## How It Works

1. Loads `.env` if present.
2. Requests `GET http://localhost:20128/v1/models`.
3. Extracts model IDs from the response.
4. Opens `~/.config/opencode/opencode.json`.
5. Rewrites only the OmniRoute model map.

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `HTTP 401` or `HTTP 403` | Check `OMNIROUTE_API_KEY`. |
| Connection refused | Start OmniRoute and confirm it listens on port `20128`. |
| opencode config not found | Create or initialize `~/.config/opencode/opencode.json` first. |
| No models synced | Confirm OmniRoute returns data from `/v1/models`. |

## Files

| File | Purpose |
| --- | --- |
| `sync_omniroute.py` | Main sync script. |
| `.env.example` | Safe environment template. |
| `.gitignore` | Ignores local secrets. |
