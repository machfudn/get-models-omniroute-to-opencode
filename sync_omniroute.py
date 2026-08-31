import json
import os
import sys
import urllib.request

# Configuration — adjust to match your setup
PORT = "20128"
OMNIROUTE_URL = f"http://localhost:{PORT}"
CONFIG_PATH = os.path.expanduser("~/.config/opencode/opencode.json")

# Load .env (if present) into environment — stdlib only, no extra dependency.
# Real secrets live in .env (gitignored); .env.example is the template.
def _load_dotenv(path=".env"):
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, _, val = line.partition("=")
                os.environ.setdefault(key.strip(), val.strip())
    except FileNotFoundError:
        pass

_load_dotenv()

# Resolve the OmniRoute API key. Precedence:
#   1. OMNIROUTE_API_KEY from environment / .env
#   2. apiKey already stored in the existing opencode config
# The resolved key always wins so we never clobber a valid key with a placeholder.
_env_key = os.environ.get("OMNIROUTE_API_KEY")

print(f"[+] Fetching models from OmniRoute at {OMNIROUTE_URL}/v1/models...")

# 1. Fetch model list from OmniRoute (requires authentication)
try:
    headers = {"User-Agent": "Mozilla/5.0"}
    if _env_key:
        headers["Authorization"] = f"Bearer {_env_key}"
    req = urllib.request.Request(f"{OMNIROUTE_URL}/v1/models", headers=headers)
    with urllib.request.urlopen(req) as response:
        data = json.loads(response.read().decode())
        models_list = [m["id"] for m in data.get("data", [])]
except urllib.error.HTTPError as e:
    print(f"[!] Failed to fetch models: HTTP {e.code}")
    print("    Check that OMNIROUTE_API_KEY is set (in .env) and OmniRoute is running on port 20128.")
    sys.exit(1)
except Exception as e:
    print(f"[!] Failed to fetch models: {e}")
    print("    Make sure OmniRoute is running on port 20128.")
    sys.exit(1)

if not models_list:
    print("[!] No models found from OmniRoute.")
    sys.exit(1)

# 2. Format the model list to match your config style (key == name)
omniroute_models = {m: {"name": m} for m in models_list}

# 3. Read existing opencode.json
existing_config = {}
if os.path.exists(CONFIG_PATH):
    try:
        with open(CONFIG_PATH, "r") as f:
            existing_config = json.load(f)
    except Exception:
        existing_config = {}

# 4. Ensure the top-level structure exists
if "$schema" not in existing_config:
    existing_config["$schema"] = "https://opencode.ai/config.json"
if "provider" not in existing_config:
    existing_config["provider"] = {}
if "omniroute" not in existing_config["provider"]:
    existing_config["provider"]["omniroute"] = {}

# 5. Update the omniroute block — preserve existing options (baseURL/apiKey),
#    only refresh the models list. apiKey is never overwritten with a placeholder.
_existing_opts = existing_config["provider"]["omniroute"].get("options", {})
_resolved_key = _env_key or _existing_opts.get("apiKey", "key")
existing_config["provider"]["omniroute"].update({
    "npm": "@ai-sdk/openai-compatible",
    "name": "OmniRoute",
    "options": {
        "baseURL": _existing_opts.get("baseURL", f"{OMNIROUTE_URL}/v1"),
        "apiKey": _resolved_key,
    },
    "models": omniroute_models,
})

# 6. Write the updated config back to disk
os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
with open(CONFIG_PATH, "w", encoding="utf-8") as f:
    json.dump(existing_config, f, indent=2, ensure_ascii=False)

print(f"[OK] Done! {len(models_list)} OmniRoute models synced to:")
print(f"    {CONFIG_PATH}")
