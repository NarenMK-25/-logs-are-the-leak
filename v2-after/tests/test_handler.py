"""Unit tests: the handler must behave the same and must not log PII."""
import io
import json
import os
import re
import sys
from unittest import mock

os.environ.setdefault("TABLE", "test-table")
os.environ.setdefault("AWS_DEFAULT_REGION", "us-east-1")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

PII = [re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
       re.compile(r"\+\d{1,3}[-\s]\d{3}[-\s]\d{4}"),
       re.compile(r"\b(?:\d{4}[ -]?){3}\d{4}\b")]

class Ctx:
    function_name = "f"; memory_limit_in_mb = 128
    invoked_function_arn = "arn:aws:lambda:us-east-1:123456789012:function:f"
    aws_request_id = "req-1"

def _load():
    with mock.patch("boto3.resource") as res:
        table = mock.MagicMock()
        res.return_value.Table.return_value = table
        import importlib, app
        importlib.reload(app)
        # send this test's log output to an in-memory buffer
        buf = io.StringIO()
        app.logger.registered_handler.setStream(buf)
        return app, table, buf

def _event(**over):
    body = {"name": "Test User", "email": "user1@example.com",
            "phone": "+1-555-0101", "card": "4111 1111 1111 1111", "message": "hi"}
    body.update(over)
    return {"httpMethod": "POST", "path": "/tickets", "body": json.dumps(body),
            "headers": {"X-Test": "user1@example.com"}}

def test_success_no_pii_in_logs():
    app, table, buf = _load()
    r = app.handler(_event(), Ctx())
    out = buf.getvalue()
    assert r["statusCode"] == 201
    table.put_item.assert_called_once()
    assert not any(p.search(out) for p in PII), out

def test_failure_path_no_pii_in_logs():
    app, table, buf = _load()
    table.put_item.side_effect = Exception("boom for user1@example.com")
    r = app.handler(_event(), Ctx())
    out = buf.getvalue()
    assert r["statusCode"] == 500
    assert "ticket_save_failed" in out
    assert not any(p.search(out) for p in PII), out
