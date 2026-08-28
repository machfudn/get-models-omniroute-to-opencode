import json
import os
import sys
import urllib.request

# Configuration — adjust to match your setup
PORT = "20128"
OMNIROUTE_URL = f"http://localhost:{PORT}"
CONFIG_PATH = os.path.expanduser("~/.config/opencode/opencode.json")

print(f"[+] Fetching models from OmniRoute at {OMNIROUTE_URL}/v1/models...")

# 1. Fetch model list from OmniRoute
try:
    req = urllib.request.Request(f"{OMNIROUTE_URL}/v1/models", headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as response:
        data = json.loads(response.read().decode())
        models_list = [m["id"] for m in data.get("data", [])]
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

# 5. Update the omniroute block exactly as in your setup
existing_config["provider"]["omniroute"] = {
    "npm": "@ai-sdk/openai-compatible",
    "name": "OmniRoute",
    "options": {
        "baseURL": f"{OMNIROUTE_URL}/v1",
        "apiKey": "key"
    },
    "models": omniroute_models
}

# 6. Write the updated config back to disk
os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
with open(CONFIG_PATH, "w", encoding="utf-8") as f:
    json.dump(existing_config, f, indent=2, ensure_ascii=False)

print(f"[OK] Done! {len(models_list)} OmniRoute models synced to:")
print(f"    {CONFIG_PATH}")
