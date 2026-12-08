from crypto_trading.security import redact_secrets

def test_redact():
    text = "api_key=sk-test1234567890abcdef"
    redacted = redact_secrets(text)
    assert "***" in redacted
    assert "sk-test" not in redacted
