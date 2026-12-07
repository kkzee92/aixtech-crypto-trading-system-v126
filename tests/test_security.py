from crypto_trading.security import redact_secrets, AuditLog, RateLimiter

def test_redact():
    text = "sk-abc123def456ghi789jkl012mno345pqr678 stu api_key=secretvalue123"
    redacted = redact_secrets(text)
    assert "sk-" not in redacted or "***" in redacted
    assert "secretvalue" not in redacted

def test_audit():
    log = AuditLog()
    h = log.log({"test": "event"})
    assert len(h) == 64
    assert log.merkle_root() != "empty"
