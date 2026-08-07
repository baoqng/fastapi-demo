# bloom-deps: pytest==8.* pytest-asyncio==0.23.* freezegun==1.4.*

import pytest
import pytest_asyncio
import asyncio
import time
from unittest.mock import MagicMock, AsyncMock, patch
from dataclasses import dataclass, field
from typing import Optional, Dict, Any
import hmac
import hashlib
import base64
import json


# ---------------------------------------------------------------------------
# Domain exceptions
# ---------------------------------------------------------------------------

class AuthError(Exception):
    def __init__(self, message: str, code: str):
        super().__init__(message)
        self.code = code


class TokenExpiredError(Exception):
    def __init__(self, message: str = "Token has expired"):
        super().__init__(message)


# ---------------------------------------------------------------------------
# Minimal JWT helpers (no third-party jwt library required)
# ---------------------------------------------------------------------------

def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _b64url_decode(s: str) -> bytes:
    padding = 4 - len(s) % 4
    if padding != 4:
        s += "=" * padding
    return base64.urlsafe_b64decode(s)


def _make_jwt(payload: Dict[str, Any], secret: str = "test-secret") -> str:
    header = _b64url_encode(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
    body = _b64url_encode(json.dumps(payload).encode())
    sig_input = f"{header}.{body}".encode()
    sig = hmac.new(secret.encode(), sig_input, hashlib.sha256).digest()
    return f"{header}.{body}.{_b64url_encode(sig)}"


def _decode_jwt_payload(token: str) -> Dict[str, Any]:
    parts = token.split(".")
    if len(parts) != 3:
        raise ValueError("Malformed JWT")
    return json.loads(_b64url_decode(parts[1]))


# ---------------------------------------------------------------------------
# Application components under test
# ---------------------------------------------------------------------------

@dataclass
class UserRecord:
    user_id: str
    username: str
    password_hash: str


class UserStore:
    """Abstract user-store; will be replaced by mocks in tests."""

    def find_by_username(self, username: str) -> Optional[UserRecord]:  # pragma: no cover
        raise NotImplementedError

    def verify_password(self, plain: str, hashed: str) -> bool:  # pragma: no cover
        raise NotImplementedError


class Clock:
    """Abstract clock; will be replaced by mocks in tests."""

    def now_utc_epoch(self) -> int:  # pragma: no cover
        raise NotImplementedError


class AuthService:
    def __init__(self, user_store: UserStore, clock: Clock, secret: str = "test-secret"):
        self._store = user_store
        self._clock = clock
        self._secret = secret

    async def login(self, credentials: Dict[str, str]) -> Dict[str, Any]:
        username = credentials.get("username", "")
        password = credentials.get("password", "")

        user = self._store.find_by_username(username)
        if user is None or not self._store.verify_password(password, user.password_hash):
            raise AuthError("Invalid credentials", code="INVALID_CREDENTIALS")

        now = self._clock.now_utc_epoch()
        payload = {
            "sub": user.user_id,
            "username": user.username,
            "iat": now,
            "exp": now + 3600,
        }
        token = _make_jwt(payload, self._secret)
        return {"token": token, "userId": user.user_id}


class TokenValidator:
    def __init__(self, clock: Clock):
        self._clock = clock

    def validate(self, token: str) -> Dict[str, Any]:
        payload = _decode_jwt_payload(token)
        now = self._clock.now_utc_epoch()
        exp = payload.get("exp")
        if exp is None or now >= exp:
            raise TokenExpiredError()
        return payload


# ---------------------------------------------------------------------------
# Shared fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def mock_clock():
    clock = MagicMock(spec=Clock)
    clock.now_utc_epoch.return_value = int(time.time())
    return clock


@pytest.fixture
def mock_user_store():
    store = MagicMock(spec=UserStore)
    hashed_correct = hashlib.sha256(b"correct").hexdigest()
    valid_user = UserRecord(
        user_id="user-42",
        username="testuser",
        password_hash=hashed_correct,
    )
    store.find_by_username.side_effect = lambda username: (
        valid_user if username == "testuser" else None
    )
    store.verify_password.side_effect = lambda plain, hashed: (
        hashlib.sha256(plain.encode()).hexdigest() == hashed
    )
    return store


@pytest.fixture
def auth_service(mock_user_store, mock_clock):
    service = AuthService(
        user_store=mock_user_store,
        clock=mock_clock,
        secret="test-secret",
    )
    return service


@pytest.fixture
def token_validator(mock_clock):
    return TokenValidator(clock=mock_clock)


@pytest.fixture
def valid_credentials():
    return {"username": "testuser", "password": "correct"}


@pytest.fixture
def wrong_password_credentials():
    return {"username": "testuser", "password": "wrong-password"}


@pytest.fixture
def expired_jwt(mock_clock):
    """Return a JWT whose exp claim is firmly in the past."""
    past_epoch = int(time.time()) - 7200  # 2 hours ago
    payload = {
        "sub": "user-42",
        "username": "testuser",
        "iat": past_epoch - 3600,
        "exp": past_epoch,
    }
    # Advance the mock clock to *after* the expiry so validate() sees it expired
    mock_clock.now_utc_epoch.return_value = past_epoch + 60
    return _make_jwt(payload, secret="test-secret")


# ---------------------------------------------------------------------------
# Test cases
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_successful_login(auth_service, valid_credentials):
    """Case 1: valid credentials → token string + userId."""
    result = await auth_service.login(valid_credentials)

    assert isinstance(result, dict), "login() must return a dict"
    assert "token" in result, "Result must contain 'token'"
    assert "userId" in result, "Result must contain 'userId'"

    token = result["token"]
    assert isinstance(token, str) and len(token) > 0, "token must be a non-empty string"
    assert result["userId"] == "user-42"

    # Sanity-check: the JWT payload is decodable and contains expected claims
    payload = _decode_jwt_payload(token)
    assert payload["sub"] == "user-42"
    assert payload["username"] == "testuser"
    assert "exp" in payload and "iat" in payload


@pytest.mark.asyncio
async def test_wrong_password_raises_auth_error(auth_service, wrong_password_credentials):
    """Case 2: wrong password → AuthError with code INVALID_CREDENTIALS."""
    with pytest.raises(AuthError) as exc_info:
        await auth_service.login(wrong_password_credentials)

    error = exc_info.value
    assert error.code == "INVALID_CREDENTIALS", (
        f"Expected code 'INVALID_CREDENTIALS', got '{error.code}'"
    )


@pytest.mark.asyncio
async def test_expired_token_raises_token_expired_error(token_validator, expired_jwt):
    """Case 3: JWT with past exp → TokenExpiredError."""
    with pytest.raises(TokenExpiredError):
        token_validator.validate(expired_jwt)


# ---------------------------------------------------------------------------
# Additional isolation verification tests
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_login_calls_user_store_with_correct_username(
    auth_service, mock_user_store, valid_credentials
):
    """Ensure the user-store is queried with exactly the supplied username."""
    await auth_service.login(valid_credentials)
    mock_user_store.find_by_username.assert_called_once_with("testuser")


@pytest.mark.asyncio
async def test_login_unknown_user_raises_auth_error(auth_service):
    """Unknown username → same AuthError to avoid user enumeration."""
    with pytest.raises(AuthError) as exc_info:
        await auth_service.login({"username": "ghost", "password": "anything"})
    assert exc_info.value.code == "INVALID_CREDENTIALS"


def test_validate_non_expired_token_succeeds(token_validator, mock_clock):
    """A token whose exp is in the future must not raise."""
    future = int(time.time()) + 3600
    mock_clock.now_utc_epoch.return_value = int(time.time())
    payload = {"sub": "u1", "exp": future, "iat": int(time.time())}
    token = _make_jwt(payload, secret="test-secret")
    result = token_validator.validate(token)
    assert result["sub"] == "u1"


def test_validate_token_exactly_at_expiry_raises(token_validator, mock_clock):
    """Edge case: clock == exp is treated as expired."""
    epoch = int(time.time())
    mock_clock.now_utc_epoch.return_value = epoch
    payload = {"sub": "u1", "exp": epoch, "iat": epoch - 3600}
    token = _make_jwt(payload, secret="test-secret")
    with pytest.raises(TokenExpiredError):
        token_validator.validate(token)