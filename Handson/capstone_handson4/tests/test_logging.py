from app.logging_config import redact_sensitive_fields


def test_sensitive_fields_are_recursively_redacted():
    result = redact_sensitive_fields(
        None,
        "info",
        {"event": "demo", "api_token": "DEMO-DO-NOT-USE", "metadata": {"Authorization": "Bearer fake"}},
    )

    assert result["api_token"] == "[REDACTED]"
    assert result["metadata"]["Authorization"] == "[REDACTED]"
    assert "DEMO-DO-NOT-USE" not in str(result)