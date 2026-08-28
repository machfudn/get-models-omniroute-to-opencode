import json
import os
import sys
import urllib.request

# Konfigurasi sesuai setup Anda
PORT = "20128"
OMNIROUTE_URL = f"http://localhost:{PORT}"
CONFIG_PATH = os.path.expanduser("~/.config/opencode/opencode.json")

print(f"[+] Menghubungi OmniRoute di {OMNIROUTE_URL}/v1/models...")

# 1. Fetch model dari OmniRoute
try:
    req = urllib.request.Request(f"{OMNIROUTE_URL}/v1/models", headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as response:
        data = json.loads(response.read().decode())
        models_list = [m["id"] for m in data.get("data", [])]
except Exception as e:
    print(f"[!] Gagal mengambil model: {e}")
    print("    Pastikan OmniRoute aktif di port 20128.")
    sys.exit(1)

if not models_list:
    print("[!] Tidak ada model yang ditemukan dari OmniRoute.")
    sys.exit(1)

# 2. Format daftar model sesuai gaya config Anda (key == name)
omniroute_models = {m: {"name": m} for m in models_list}

# 3. Baca config opencode.json yang ada
existing_config = {}
if os.path.exists(CONFIG_PATH):
    try:
        with open(CONFIG_PATH, "r") as f:
            existing_config = json.load(f)
    except Exception:
        existing_config = {}

# 4. Pastikan struktur utama ada
if "$schema" not in existing_config:
    existing_config["$schema"] = "https://opencode.ai/config.json"
if "provider" not in existing_config:
    existing_config["provider"] = {}

# 5. Update bagian omniroute dengan opsi persis seperti milik Anda
existing_config["provider"]["omniroute"] = {
    "npm": "@ai-sdk/openai-compatible",
    "name": "OmniRoute",
    "options": {
        "baseURL": f"{OMNIROUTE_URL}/v1",
        "apiKey": "key"
    },
    "models": omniroute_models
}

# 6. Simpan kembali ke opencode.json
os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
with open(CONFIG_PATH, "w", encoding="utf-8") as f:
    json.dump(existing_config, f, indent=2, ensure_ascii=False)

print(f"[✔] Berhasil! Total {len(models_list)} model OmniRoute tersinkronisasi ke:")
print(f"    {CONFIG_PATH}")
