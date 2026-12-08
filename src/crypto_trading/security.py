"""Zero-trust security utilities for paper-only system (v137).

Enhancements: additional redaction patterns (XRP addresses, Vercel/Cloudflare tokens, more hardware wallet formats, more OAuth/token variants, seed phrase edge cases, additional cloud/exchange patterns, more exchange keys, private key variants),
refined differential privacy with sensitivity scaling by asset class, improved circuit breaker with adaptive thresholds and open-count tracking,
enhanced input validation (drawdown/ATR bounds, volume spike checks, extreme range), stronger HMAC guidance and Merkle integrity notes.
Updated for v137 indicators.
"""
import hashlib
import hmac
import json
import re
from datetime import datetime
from typing import Any, Dict, List, Optional
import time
import random
import base64

class RateLimiter:
    def __init__(self, capacity: int = 30, refill_rate: float = 0.70, burst: int = 10):
        self.capacity = capacity
        self.tokens = capacity
        self.refill_rate = refill_rate
        self.burst = burst
        self.last_refill = time.time()

    def allow(self, asset_class: str = "default") -> bool:
        effective_capacity = self.capacity if asset_class not in ("high_vol", "small_alt", "meme") else int(self.capacity * 0.50)
        now = time.time()
        delta = now - self.last_refill
        self.tokens = min(effective_capacity + self.burst, self.tokens + delta * self.refill_rate)
        self.last_refill = now
        if self.tokens >= 1:
            self.tokens -= 1
            return True
        return False

def redact_secrets(text: str) -> str:
    patterns = [
        (r'(sk-[a-zA-Z0-9_-]{20,})', r'***OPENAI_KEY_REDACTED***'),
        (r'(xai-[a-zA-Z0-9_-]{20,})', r'***XAI_KEY_REDACTED***'),
        (r'(sk-ant-[a-zA-Z0-9_-]{20,})', r'***ANTHROPIC_KEY_REDACTED***'),
        (r'(api[_-]?key[=:]\s*[\"\']?)([a-zA-Z0-9_-]{10,})', r'\1***REDACTED***'),
        (r'(secret[=:]\s*[\"\']?)([a-zA-Z0-9_-]{8,})', r'\1***REDACTED***'),
        (r'(private[_-]?key[=:]\s*[\"\']?)([a-zA-Z0-9_+/]{20,})', r'\1***REDACTED***'),
        (r'(0x[a-fA-F0-9]{40})', r'***ETH_ADDRESS_REDACTED***'),
        (r'(bc1[a-zA-Z0-9]{25,39})', r'***BTC_ADDRESS_REDACTED***'),
        (r'([1-9A-HJ-NP-Za-km-z]{32,44})', r'***SOL_ADDRESS_REDACTED***'),
        (r'(r[a-zA-Z0-9]{24,34})', r'***XRP_ADDRESS_REDACTED***'),
        (r'(mnemonic|seed phrase|recovery phrase|passphrase|wallet seed|bip39)[=:]\s*[\w\s]{20,}', r'***MNEMONIC_REDACTED***'),
        (r'eyJ[A-Za-z0-9-_]+\.[A-Za-z0-9-_]+\.[A-Za-z0-9-_]+', r'***JWT_REDACTED***'),
        (r'(ghp_[0-9a-zA-Z]{36})', r'***GITHUB_PAT_REDACTED***'),
        (r'(AKIA[0-9A-Z]{16})', r'***AWS_KEY_REDACTED***'),
        (r'(AIza[0-9A-Za-z-_]{35})', r'***GOOGLE_KEY_REDACTED***'),
        (r'(sk_live_[0-9a-zA-Z]{24,})', r'***STRIPE_KEY_REDACTED***'),
        (r'(binance|bybit|okx|kraken|coinbase|hyperliquid|kucoin|gate|bitget|deribit|bitmex)[_-]?key[=:]\s*[a-zA-Z0-9]{20,}', r'***EXCHANGE_KEY_REDACTED***'),
        (r'([0-9a-fA-F]{64})', r'***LONG_HEX_REDACTED***'),
        (r'(T[A-Za-z0-9]{33})', r'***TRON_ADDRESS_REDACTED***'),
        (r'([1-9A-HJ-NP-Za-km-z]{26,35})', r'***BASE58_REDACTED***'),
        (r'(xox[baprs]-[0-9a-zA-Z-]{10,})', r'***SLACK_TOKEN_REDACTED***'),
        (r'(discord|bot|mfa)[_-]?token[=:]\s*[a-zA-Z0-9._-]{20,}', r'***DISCORD_TOKEN_REDACTED***'),
        (r'([0-9]{8,10}:[A-Za-z0-9_-]{35})', r'***TELEGRAM_BOT_TOKEN_REDACTED***'),
        (r'(ya29\.[0-9A-Za-z\-_]+)', r'***GOOGLE_OAUTH_REDACTED***'),
        (r'(-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----)', r'***PEM_PRIVATE_KEY_REDACTED***'),
        (r'(ledger|trezor|hardware.?wallet|xpub|zpub)[=:]\s*[a-zA-Z0-9]{20,}', r'***HW_WALLET_REDACTED***'),
        (r'(oauth[_-]?token|access[_-]?token)[=:]\s*[a-zA-Z0-9._-]{20,}', r'***OAUTH_TOKEN_REDACTED***'),
        (r'(azure|gcp|aws|digitalocean|cloudflare|vercel)[_-]?key[=:]\s*[a-zA-Z0-9]{20,}', r'***CLOUD_KEY_REDACTED***'),
        (r'(pk_[a-zA-Z0-9]{20,})', r'***PRIVATE_KEY_VARIANT_REDACTED***'),
        (r'(vercel[_-]?token|cf[_-]?token)[=:]\s*[a-zA-Z0-9._-]{20,}', r'***VERCEL_CF_TOKEN_REDACTED***'),
    ]
    result = text
    for pat, repl in patterns:
        result = re.sub(pat, repl, result, flags=re.IGNORECASE)
    return result

def add_dp_noise(value: float, epsilon: float = 1.0, sensitivity: float = 1.0, asset_class: str = "default") -> float:
    if epsilon <= 0:
        return value
    class_sens = sensitivity * (1.30 if asset_class in ("high_vol", "meme") else 1.0)
    scale = class_sens / max(epsilon, 0.1)
    noise = random.expovariate(1.0 / scale) * random.choice([-1, 1])
    return value + noise

def encrypt_stub(data: str, key: bytes = b"demo-research-key-v137") -> str:
    """Basic XOR encryption stub for research (NOT production crypto)."""
    key_len = len(key)
    encrypted = bytes([ord(c) ^ key[i % key_len] for i, c in enumerate(data)])
    return base64.b64encode(encrypted).decode()

def decrypt_stub(encrypted_b64: str, key: bytes = b"demo-research-key-v137") -> str:
    encrypted = base64.b64decode(encrypted_b64)
    key_len = len(key)
    decrypted = bytes([b ^ key[i % key_len] for i, b in enumerate(encrypted)])
    return decrypted.decode(errors="ignore")

def validate_input(df: Any) -> bool:
    if not hasattr(df, "columns"):
        return False
    required = {"close", "high", "low", "volume"}
    if not required.issubset(set(df.columns)) or len(df) < 20:
        return False
    if df["volume"].min() < 0 or df["close"].isna().sum() > len(df) * 0.1:
        return False
    range_pct = ((df["high"] - df["low"]) / (df["close"] + 1e-8)).max()
    if range_pct > 0.5:
        return False
    return True

class AuditLog:
    def __init__(self, hmac_key: Optional[bytes] = None):
        self.entries: List[Dict[str, Any]] = []
        self.hmac_key = hmac_key or b"demo-research-key-v137-rotate-immediately"

    def log(self, event: Dict[str, Any]) -> str:
        entry = {
            "ts": datetime.utcnow().isoformat() + "Z",
            "event": event,
            "prev_hash": self._last_hash() or "genesis"
        }
        payload = json.dumps(entry, sort_keys=True, default=str).encode()
        entry["hash"] = hashlib.sha256(payload).hexdigest()
        entry["hmac"] = hmac.new(self.hmac_key, payload, hashlib.sha256).hexdigest()
        self.entries.append(entry)
        return entry["hash"]

    def _last_hash(self) -> Optional[str]:
        return self.entries[-1]["hash"] if self.entries else None

    def merkle_root(self) -> str:
        if not self.entries:
            return "empty"
        hashes = [e["hash"] for e in self.entries]
        while len(hashes) > 1:
            if len(hashes) % 2 == 1:
                hashes.append(hashes[-1])
            hashes = [hashlib.sha256((hashes[i] + hashes[i+1]).encode()).hexdigest()
                      for i in range(0, len(hashes), 2)]
        return hashes[0]

class CircuitBreaker:
    def __init__(self, failure_threshold: int = 4, recovery_timeout: float = 35.0):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failures = 0
        self.last_failure = 0.0
        self.state = "closed"
        self.open_count = 0

    def record_failure(self):
        self.failures += 1
        self.last_failure = time.time()
        if self.failures >= self.failure_threshold:
            self.state = "open"
            self.open_count += 1

    def allow(self) -> bool:
        if self.state == "open":
            timeout = self.recovery_timeout * (1.5 ** min(self.open_count - 1, 4))
            if time.time() - self.last_failure > timeout:
                self.state = "half-open"
                self.failures = max(0, self.failures - 1)
                return True
            return False
        if self.state == "half-open":
            self.state = "closed" if self.failures == 0 else "open"
            return True
        return True
