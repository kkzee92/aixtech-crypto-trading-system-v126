"""Zero-trust security utilities for paper-only system (v126)."""
import hashlib
import hmac
import json
import re
from datetime import datetime
from typing import Any, Dict, List, Optional
import time
import numpy as np

class RateLimiter:
    def __init__(self, capacity: int = 35, refill_rate: float = 0.8, burst: int = 12):
        self.capacity = capacity
        self.tokens = capacity
        self.refill_rate = refill_rate
        self.burst = burst
        self.last_refill = time.time()

    def allow(self) -> bool:
        now = time.time()
        self.tokens = min(self.capacity + self.burst, self.tokens + (now - self.last_refill) * self.refill_rate)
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
        (r'(api[_-]?key[=:]\s*["\']?)([a-zA-Z0-9_-]{10,})', r'\1***REDACTED***'),
        (r'(secret[=:]\s*["\']?)([a-zA-Z0-9_-]{8,})', r'\1***REDACTED***'),
        (r'(private[_-]?key[=:]\s*["\']?)([a-zA-Z0-9_-]{20,})', r'\1***REDACTED***'),
        (r'(0x[a-fA-F0-9]{40})', r'***ETH_ADDRESS_REDACTED***'),
        (r'(bc1[a-zA-Z0-9]{25,39})', r'***BTC_ADDRESS_REDACTED***'),
        (r'([1-9A-HJ-NP-Za-km-z]{32,44})', r'***SOL_ADDRESS_REDACTED***'),
        (r'(mnemonic|seed phrase)[=:]\s*[\w\s]{20,}', r'***MNEMONIC_REDACTED***'),
        (r'eyJ[A-Za-z0-9-_]+\.[A-Za-z0-9-_]+\.[A-Za-z0-9-_]+', r'***JWT_REDACTED***'),
        (r'(ghp_[0-9a-zA-Z]{36})', r'***GITHUB_PAT_REDACTED***'),
        (r'(AKIA[0-9A-Z]{16})', r'***AWS_KEY_REDACTED***'),
        (r'(AIza[0-9A-Za-z\-_]{35})', r'***GOOGLE_KEY_REDACTED***'),
        (r'(sk_live_[0-9a-zA-Z]{24,})', r'***STRIPE_KEY_REDACTED***'),
        (r'([0-9a-fA-F]{64})', r'***HEX_PRIVATE_KEY_REDACTED***'),
        (r'(bot[0-9]+:[A-Za-z0-9_-]{30,})', r'***TELEGRAM_BOT_TOKEN_REDACTED***'),
        (r'(discord[_-]?token[=:]\s*["\']?)([a-zA-Z0-9._-]{20,})', r'\1***DISCORD_TOKEN_REDACTED***'),
        (r'(binance[_-]?api[_-]?key[=:]\s*["\']?)([a-zA-Z0-9]{20,})', r'\1***BINANCE_KEY_REDACTED***'),
        (r'(bybit[_-]?api[_-]?key[=:]\s*["\']?)([a-zA-Z0-9]{20,})', r'\1***BYBIT_KEY_REDACTED***'),
        (r'([a-zA-Z0-9]{64,})', r'***LONG_SECRET_REDACTED***'),  # catch-all for long keys
    ]
    result = text
    for pat, repl in patterns:
        result = re.sub(pat, repl, result, flags=re.IGNORECASE)
    return result

def add_differential_privacy_noise(value: float, epsilon: float = 1.0, sensitivity: float = 1.0) -> float:
    """Stub for Laplace noise on sensitive signals (research only)."""
    scale = sensitivity / (epsilon + 1e-8)
    noise = np.random.laplace(0, scale)
    return value + noise

def compute_anomaly_score(df: pd.DataFrame) -> float:
    """Simple multi-stat anomaly proxy for risk gating."""
    if len(df) < 20:
        return 0.0
    returns = df["close"].pct_change().dropna()
    vol = returns.std()
    skew = returns.skew()
    # Residual-like and entropy proxy
    residual_std = returns.rolling(10).std().iloc[-1] or 0
    return float(min(5.0, abs(skew) + vol * 20 + residual_std * 50))

class AuditLog:
    def __init__(self, hmac_key: Optional[bytes] = None):
        self.entries: List[Dict[str, Any]] = []
        self.hmac_key = hmac_key or b"demo-research-key-v126"
        self.key_rotation_stub = "rotate every 90 days in production; use hardware-backed keys if possible; zero-downtime rotation supported via dual-key verification"

    def log(self, event: Dict[str, Any]) -> str:
        entry = {
            "ts": datetime.utcnow().isoformat() + "Z",
            "event": event,
            "prev_hash": self._last_hash() or "genesis",
            "key_rotation_note": self.key_rotation_stub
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
    def __init__(self, failure_threshold: int = 5, recovery_timeout: float = 60.0):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failures = 0
        self.last_failure = 0.0
        self.state = "closed"  # closed, open, half-open

    def record_failure(self):
        self.failures += 1
        self.last_failure = time.time()
        if self.failures >= self.failure_threshold:
            self.state = "open"

    def allow(self) -> bool:
        if self.state == "open":
            if time.time() - self.last_failure > self.recovery_timeout:
                self.state = "half-open"
                return True
            return False
        if self.state == "half-open":
            # Success resets in caller; here allow trial
            return True
        return True

    def record_success(self):
        self.failures = 0
        self.state = "closed"
