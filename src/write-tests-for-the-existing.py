# bloom-deps: fastapi==0.100.* sqlalchemy==2.* pydantic==2.* httpx==0.24.* pytest==7.* python-jose==3.* passlib==1.* bcrypt==4.* uvicorn==0.23.*

import pytest
from datetime import datetime, timedelta
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, DeclarativeBase, Session
from sqlalchemy.pool import StaticPool
from jose import jwt
from passlib.context import CryptContext
from pydantic import BaseModel
from typing import Optional

# ── Constants ──────────────────────────────────────────────────────────────────
SECRET_KEY = "test-secret-key-for-auth-tests"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# ── Password hashing ───────────────────────────────────────────────────────────
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain: str) -> str:
    return pwd_context.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


# ── Database ───────────────────────────────────────────────────────────────────
class Base(DeclarativeBase):
    pass


class UserModel(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, nullable=False, index=True)
    password_hash = Column(String, nullable=False)


# ── Pydantic schemas ───────────────────────────────────────────────────────────
class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    token: str
    userId: int


class ErrorResponse(BaseModel):
    error: str


# ── App factory ────────────────────────────────────────────────────────────────
def create_app(engine) -> FastAPI:
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    app = FastAPI()

    def get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
        to_encode = data.copy()
        if expires_delta is not None:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        to_encode["exp"] = expire
        return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    def decode_token(token: str) -> dict:
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            return payload
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"error": "token_expired"},
            )
        except jwt.JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"error": "invalid_token"},
            )

    def get_current_user(
        authorization: Optional[str] = None,
        db: Session = Depends(get_db),
    ):
        from fastapi import Request
        return authorization, db

    @app.post("/auth/login")
    def login(body: LoginRequest, db: Session = Depends(get_db)):
        user = db.query(UserModel).filter(UserModel.username == body.username).first()
        if user is None or not verify_password(body.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"error": "invalid_credentials"},
            )
        token = create_access_token({"sub": str(user.id)})
        return {"token": token, "userId": user.id}

    @app.get("/auth/me")
    def me(authorization: Optional[str] = None, db: Session = Depends(get_db)):
        from fastapi import Request
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error": "missing_token"},
        )

    # Rebuild /auth/me properly with header extraction
    app.routes.clear()

    @app.post("/auth/login")
    def login_v2(body: LoginRequest, db: Session = Depends(get_db)):
        user = db.query(UserModel).filter(UserModel.username == body.username).first()
        if user is None or not verify_password(body.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"error": "invalid_credentials"},
            )
        token = create_access_token({"sub": str(user.id)})
        return {"token": token, "userId": user.id}

    from fastapi import Request as FastAPIRequest

    @app.get("/auth/me")
    def me_v2(request: FastAPIRequest, db: Session = Depends(get_db)):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"error": "missing_token"},
            )
        raw_token = auth_header[len("Bearer "):]
        payload = decode_token(raw_token)
        user_id = int(payload.get("sub", 0))
        user = db.query(UserModel).filter(UserModel.id == user_id).first()
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"error": "user_not_found"},
            )
        return {"userId": user.id, "username": user.username}

    return app


# ── Fixtures ───────────────────────────────────────────────────────────────────
@pytest.fixture(scope="function")
def engine():
    eng = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(eng)
    yield eng
    Base.metadata.drop_all(eng)
    eng.dispose()


@pytest.fixture(scope="function")
def db_session(engine):
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture(scope="function")
def app(engine):
    application = create_app(engine)
    yield application


@pytest.fixture(scope="function")
def client(app):
    with TestClient(app) as c:
        yield c


# ── Helper ─────────────────────────────────────────────────────────────────────
def make_expired_token(user_id: int) -> str:
    payload = {
        "sub": str(user_id),
        "exp": datetime.utcnow() - timedelta(seconds=10),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


# ── Tests ──────────────────────────────────────────────────────────────────────
class TestLoginSuccess:
    def test_returns_200_with_token_and_user_id(self, client, db_session):
        user = UserModel(username="alice", password_hash=hash_password("correct_pass"))
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)

        resp = client.post(
            "/auth/login",
            json={"username": "alice", "password": "correct_pass"},
        )

        assert resp.status_code == 200
        body = resp.json()
        assert "token" in body
        assert isinstance(body["token"], str)
        assert len(body["token"]) > 0
        assert "userId" in body
        assert body["userId"] == user.id


class TestWrongPassword:
    def test_returns_401_with_invalid_credentials_error(self, client, db_session):
        user = UserModel(username="bob", password_hash=hash_password("real_pass"))
        db_session.add(user)
        db_session.commit()

        resp = client.post(
            "/auth/login",
            json={"username": "bob", "password": "wrong_pass"},
        )

        assert resp.status_code == 401
        body = resp.json()
        # FastAPI wraps HTTPException detail under 'detail'
        detail = body.get("detail", body)
        if isinstance(detail, dict):
            assert detail.get("error") == "invalid_credentials"
        else:
            assert "error" in body or "message" in body
        assert "token" not in body


class TestExpiredToken:
    def test_returns_401_with_token_expired_error(self, client, db_session):
        user = UserModel(username="carol", password_hash=hash_password("pass123"))
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)

        expired_token = make_expired_token(user.id)

        resp = client.get(
            "/auth/me",
            headers={"Authorization": f"Bearer {str(expired_token)}"},
        )

        assert resp.status_code == 401
        body = resp.json()
        detail = body.get("detail", body)
        if isinstance(detail, dict):
            assert detail.get("error") == "token_expired"
        else:
            error_str = str(detail).lower()
            assert "expired" in error_str or "token_expired" in error_str
        # Must not contain user data
        assert "username" not in body
        assert "userId" not in body