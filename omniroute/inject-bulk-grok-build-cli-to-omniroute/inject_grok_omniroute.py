#!/usr/bin/env python3
"""
Bulk-inject Grok CLI (grok-cli) OAuth accounts into the OmniRoute DB.

Equivalent to the 9Router inject script, but adapted to the OmniRoute schema
(~/.omniroute/storage.sqlite -> `provider_connections` table).

Main differences from 9Router:
  * tokens are stored in dedicated columns (access_token/refresh_token/expires_at/dst),
    not in a single JSON `data` field.
  * deduplication uses email (not id), matching OmniRoute's persistOAuthConnection
    behavior (src/lib/oauth/connectionPersistence.ts).
  * tokens are encrypted with AES-256-GCM (`enc:v1:...`) when STORAGE_ENCRYPTION_KEY
    is available (mirrors src/lib/db/encryption.ts). Without it, tokens are stored
    as plaintext; OmniRoute decrypt() passes non-enc:v1 values through unchanged.

Input `grok_accounts.txt` follows the 9Router format: one or more JSON blocks
`{...}` separated by lines or commas. Recognized keys:
  accessToken / access_token, refreshToken / refresh_token,
  idToken / id_token, email, id (userId), name, expiresAt (ms|ISO).
Nested ~/.grok/auth.json-style input is also supported:
  {"https://auth.x.ai::<client_id>": {"key", "refresh_token", "email", ...}}
"""

import hashlib
import json
import os
import re
import sqlite3
import sys
import time
import uuid
from datetime import datetime, timezone

DEFAULT_DB = os.path.expanduser("~/.omniroute/storage.sqlite")
DEFAULT_KEY = os.path.expanduser("~/.omniroute/.env")
DEFAULT_ACCOUNTS = "grok_accounts.txt"
PROVIDER = "grok-cli"
SCOPE = "openid profile email offline_access grok-cli:access api:access"

ENCRYPT_PREFIX = "enc:v1:"
ENCRYPT_SALT = b"omniroute-field-encryption-v1"


def utc_now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def normalize_expires(expires, access_token):
    now_ms = int(time.time() * 1000)
    target_ms = None

    if isinstance(expires, (int, float)):
        if expires > 10_000_000_000:  # ms epoch
            target_ms = int(expires)
        else:  # seconds epoch
            target_ms = int(expires) * 1000
    elif isinstance(expires, str):
        try:
            target_ms = int(datetime.fromisoformat(expires.replace("Z", "+00:00")).timestamp() * 1000)
        except ValueError:
            pass
    if target_ms is None:
        jwt_exp = jwt_claim(access_token, "exp")
        if jwt_exp:
            target_ms = int(jwt_exp) * 1000

    if target_ms is None:
        target_ms = now_ms + 21600 * 1000  # default 6 hours

    expires_in = max(1, (target_ms - now_ms) // 1000)
    expires_at = (
        datetime.fromtimestamp(target_ms / 1000, timezone.utc)
        .isoformat(timespec="milliseconds")
        .replace("+00:00", "Z")
    )
    return expires_in, expires_at


def jwt_claim(token, claim):
    if not isinstance(token, str) or not token.startswith("eyJ"):
        return None
    try:
        parts = token.split(".")
        if len(parts) != 3:
            return None
        payload = parts[1]
        payload += "=" * (-len(payload) % 4)
        data = json.loads(__import__("base64").urlsafe_b64decode(payload).decode("utf-8"))
        return data.get(claim)
    except Exception:
        return None


def unpack_account(obj):
    """Normalize one JSON block into a standard token dict (snake_case)."""
    entry = {}
    for key, value in obj.items():
        if isinstance(value, dict) and "key" in value:
            entry = value
            break
    if not entry and isinstance(obj.get("accessToken"), dict):
        entry = obj["accessToken"]

    def pick(*keys, default=None):
        for k in keys:
            if obj.get(k) not in (None, ""):
                return obj[k]
            if entry.get(k) not in (None, ""):
                return entry[k]
        return default

    at = pick("accessToken", "access_token", "key")
    if not isinstance(at, str) or not at:
        return None

    return {
        "accessToken": at,
        "refreshToken": pick("refreshToken", "refresh_token", "refresh_token", default=""),
        "idToken": pick("idToken", "id_token", default=""),
        "email": pick("email", default=obj.get("name", "")),
        "userId": pick("id", "user_id", "userId", default=""),
        "name": obj.get("name", ""),
        "expires": pick("expiresAt", "expires_at", default=None),
        "tier": pick("tier", "subscriptionTier", default=1),
        "principalType": entry.get("principal_type") or obj.get("principalType", ""),
        "principalId": entry.get("principal_id") or obj.get("principalId", ""),
        "teamId": entry.get("team_id") or obj.get("teamId", ""),
        "organizationId": entry.get("organization_id") or obj.get("organizationId", ""),
    }


def parse_units(text):
    units, stack, start = [], 0, -1
    for i, ch in enumerate(text):
        if ch == "{":
            if stack == 0:
                start = i
            stack += 1
        elif ch == "}":
            if stack > 0:
                stack -= 1
                if stack == 0 and start != -1:
                    units.append(text[start : i + 1].strip())
                    start = -1
    return units


# --- encryption (mirror src/lib/db/encryption.ts) ---
try:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    HAVE_CRYPTO = True
except ImportError:
    HAVE_CRYPTO = False


def build_encryptor(secret):
    if not secret:
        return None
    if not HAVE_CRYPTO:
        print("⚠️  cryptography is not installed — tokens will be stored as plaintext (still readable by OmniRoute).", file=sys.stderr)
        return None
    key = hashlib.scrypt(secret.encode("utf-8"), salt=ENCRYPT_SALT, n=16384, r=8, p=1, dklen=32, maxmem=64 * 1024 * 1024)

    def _encrypt(plain):
        if not plain:
            return plain
        iv = os.urandom(16)
        ct = AESGCM(key).encrypt(iv, plain.encode("utf-8"), None)
        return f"{ENCRYPT_PREFIX}{iv.hex()}:{ct[:-16].hex()}:{ct[-16:].hex()}"

    return _encrypt


def load_encryption_key():
    key = os.environ.get("STORAGE_ENCRYPTION_KEY")
    if key:
        return key.strip()
    try:
        with open(DEFAULT_KEY, "r", encoding="utf-8") as f:
            for line in f:
                m = re.match(r"^\s*STORAGE_ENCRYPTION_KEY\s*=\s*(.+?)\s*$", line)
                if m:
                    return m.group(1)
    except FileNotFoundError:
        pass
    return None


def backup_db(conn, db_path):
    base = os.path.dirname(db_path)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    dest = os.path.join(base, f"storage.sqlite.bak-{ts}")
    try:
        with sqlite3.connect(dest) as bak:
            bak.execute("PRAGMA busy_timeout=8000")
            conn.backup(bak)
        print(f"📦 Backup: {dest}")
    except Exception as e:
        print(f"⚠️  Backup failed ({e}) — continuing without a backup.")


def main():
    accounts_file = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_ACCOUNTS
    db_path = os.environ.get("OMNIROUTE_DB", DEFAULT_DB)

    if not os.path.exists(db_path):
        print(f"❌ Error: OmniRoute database not found at {db_path}")
        sys.exit(1)
    if not os.path.exists(accounts_file):
        print(f"❌ Error: account file not found: {accounts_file}")
        sys.exit(1)

    with open(accounts_file, "r", encoding="utf-8") as f:
        text = f.read()

    blocks = parse_units(text)
    if not blocks:
        print("❌ No JSON blocks found in the account file.")
        sys.exit(1)

    encrypt = build_encryptor(load_encryption_key())

    conn = sqlite3.connect(db_path, timeout=30)
    conn.execute("PRAGMA busy_timeout=8000")
    cur = conn.cursor()
    backup_db(conn, db_path)

    inserted = updated = skipped = 0
    for b in blocks:
        try:
            obj = json.loads(b)
            acc = unpack_account(obj)
            if not acc:
                skipped += 1
                continue

            email = acc["email"] or acc["name"]
            now = utc_now_iso()
            if not email:
                email = "grok-" + uuid.uuid4().hex[:8]

            expires_in, expires_at = normalize_expires(acc["expires"], acc["accessToken"])

            psd = {"userId": acc["userId"] or (jwt_claim(acc["accessToken"], "sub") or ""), "email": email, "tier": acc["tier"]}
            for k in ("principalType", "principalId", "teamId", "organizationId"):
                if acc.get(k):
                    psd[k] = acc[k]

            scope = obj.get("scope") or SCOPE

            cur.execute(
                "SELECT id, priority FROM provider_connections WHERE provider=? AND auth_type='oauth' AND email=?",
                (PROVIDER, email),
            )
            row = cur.fetchone()

            def enc(v):
                return encrypt(v) if encrypt else v

            if row:
                conn_id, priority = row
                cur.execute(
                    """
                    UPDATE provider_connections SET
                        name=?, display_name=?, access_token=?, refresh_token=?, id_token=?,
                        expires_at=?, token_expires_at=?, expires_in=?, scope=?, test_status='active',
                        is_active=1, provider_specific_data=?, error_code=NULL, last_error=NULL,
                        updated_at=?
                    WHERE id=?
                    """,
                    (
                        email, email,
                        enc(acc["accessToken"]), enc(acc["refreshToken"]),
                        enc(acc["idToken"]) if acc["idToken"] else None,
                        expires_at, expires_at, expires_in, scope,
                        json.dumps(psd, ensure_ascii=False),
                        now, conn_id,
                    ),
                )
                updated += 1
            else:
                cur.execute(
                    "SELECT COALESCE(MAX(priority), 0) + 1 FROM provider_connections WHERE provider=?",
                    (PROVIDER,),
                )
                priority = cur.fetchone()[0]
                cur.execute(
                    """
                    INSERT INTO provider_connections (
                        id, provider, auth_type, name, email, priority, is_active,
                        access_token, refresh_token, id_token, expires_at, token_expires_at,
                        expires_in, scope, test_status, provider_specific_data, display_name,
                        proxy_enabled, per_key_proxy_enabled, quota_visible, created_at, updated_at
                    ) VALUES (?, ?, 'oauth', ?, ?, ?, 1, ?, ?, ?, ?, ?, ?, ?, 'active', ?, ?, 1, 0, 1, ?, ?)
                    """,
                    (
                        str(uuid.uuid4()), PROVIDER, email, email, priority,
                        enc(acc["accessToken"]), enc(acc["refreshToken"]),
                        enc(acc["idToken"]) if acc["idToken"] else None,
                        expires_at, expires_at, expires_in, scope,
                        json.dumps(psd, ensure_ascii=False), email, now, now,
                    ),
                )
                inserted += 1
        except Exception:
            skipped += 1

    conn.commit()

    print("\n📊 Summary:")
    print(f"   ➕ Insert : {inserted}")
    print(f"   🔄 Update : {updated}")
    print(f"   ⏭  Skip   : {skipped}")

    print("\n🔍 Active grok-cli accounts in OmniRoute:")
    for _id, _email, _exp, _prio in cur.execute(
        "SELECT id, email, expires_at, priority FROM provider_connections WHERE provider=? AND is_active=1 ORDER BY priority",
        (PROVIDER,),
    ):
        print(f"   • {_email}  (priority {_prio}, expires {_exp}, id {_id[:8]}…)")

    conn.close()


if __name__ == "__main__":
    main()
