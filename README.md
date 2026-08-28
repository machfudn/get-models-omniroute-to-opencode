# sync-omniroute-to-opencode

Sync the model list from [OmniRoute](https://github.com/danielmiessler/OmniRoute) into your [opencode](https://opencode.ai) configuration automatically.

No more copy-pasting model IDs one by one. Run one script and `opencode.json` instantly contains every model available in OmniRoute.

## Features

- Pulls the model list directly from OmniRoute's `/v1/models` endpoint.
- Writes the result to `~/.config/opencode/opencode.json` without touching other providers.
- Updates only the `provider.omniroute.models` block — your other config stays intact.
- Zero extra dependencies — uses only the Python standard library.

## Requirements

- Python 3.7+
- OmniRoute running on `http://localhost:20128`
- opencode installed with an existing `~/.config/opencode/opencode.json`

## Installation

```bash
git clone https://github.com/machfudin/sync-omniroute-to-opencode.git
cd sync-omniroute-to-opencode
```

## Usage

```bash
python sync_omniroute.py
```

Expected output:

```
[+] Fetching models from OmniRoute at http://localhost:20128/v1/models...
[OK] Done! 42 OmniRoute models synced to:
    /home/user/.config/opencode/opencode.json
```

## Configuration

Edit the variables at the top of `sync_omniroute.py` if your setup differs:

| Variable        | Default                            | Description                          |
| --------------- | ---------------------------------- | ------------------------------------ |
| `PORT`          | `20128`                            | Port where OmniRoute is running      |
| `OMNIROUTE_URL` | `http://localhost:{PORT}`           | Base URL of OmniRoute                |
| `CONFIG_PATH`   | `~/.config/opencode/opencode.json` | Path to your opencode config file    |

## How It Works

1. The script calls `GET /v1/models` on OmniRoute.
2. Each model is turned into an `{"name": "<id>"}` entry under `provider.omniroute.models`.
3. The existing `opencode.json` is read, the `omniroute` block is updated, and the file is written back.

## License

MIT
