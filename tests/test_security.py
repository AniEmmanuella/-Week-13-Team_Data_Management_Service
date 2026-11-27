from types import SimpleNamespace
import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
import app.core.security as security


def test_missing_configured_token_returns_service_unavailable(monkeypatch):
    monkeypatch.setattr(security, "settings", SimpleNamespace(api_token=""))
    with pytest.raises(HTTPException) as exc:
        security.require_api_token(None)
    assert exc.value.status_code == 503


def test_invalid_token_is_rejected(monkeypatch):
    monkeypatch.setattr(security, "settings", SimpleNamespace(api_token="correct"))
    credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="wrong")
    with pytest.raises(HTTPException) as exc:
        security.require_api_token(credentials)
    assert exc.value.status_code == 401


def test_valid_token_is_accepted(monkeypatch):
    monkeypatch.setattr(security, "settings", SimpleNamespace(api_token="correct"))
    credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="correct")
    assert security.require_api_token(credentials) is True
