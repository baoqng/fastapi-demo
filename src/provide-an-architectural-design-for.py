# bloom-deps: flask==3.* flask-jwt-extended==4.* sqlalchemy==2.* pytest==8.* httpx==0.27.* pyjwt==2.*

from flask import Flask, jsonify, request
from flask_jwt_extended import (
    JWTManager, create_access_token, jwt_required, get_jwt_identity
)
from sqlalchemy import create_engine, Column, Integer, String, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker
import hashlib
import os
import re

app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = os.environ.get("JWT_SECRET_KEY", "dev-secret-key-not-for-production")
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = 3600

jwt = JWTManager(app)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String(80), unique=True, nullable=False)
    password_hash = Column(String(256), nullable=False)
    email = Column(String(120), unique=True, nullable=False)


DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./app.db")
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine)


def init_db():
    Base.metadata.create_all(bind=engine)


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def normalize_ipv6_input(host: str) -> str:
    """Wrap IPv6 addresses in brackets on input."""
    if ":" in host and not host.startswith("["):
        return f"[{host}]"
    return host


def normalize_ipv6_output(host: str) -> str:
    """Strip brackets from IPv6 addresses on output."""
    if host.startswith("[") and host.endswith("]"):
        return host[1:-1]
    return host


def safe_url_string(url_or_path) -> str:
    """Convert URL/path objects to strings before passing to external libraries."""
    return str(url_or_path)


# ─── Architectural Design Data ───────────────────────────────────────────────

ARCHITECTURAL_DESIGN = {
    "project": "Modern Farmhouse — Lakefront Residence",
    "site": {
        "lot_size_acres": 3,
        "frontage": "lake",
        "home_position": "centered on lot",
        "lake_setback_ft": 50,
        "front_orientation": "road-facing",
        "rear_orientation": "lake-facing",
    },
    "home_specifications": {
        "style": "Modern Farmhouse",
        "stories": 2,
        "total_livable_area_sqft": 3800,
        "rooms": {
            "bedrooms": 4,
            "bathrooms_full": 3,
            "bathrooms_half": 1,
            "layout": "open-plan kitchen/living/dining",
            "garage": "2-car attached",
            "home_office": True,
        },
        "rear_elevation": {
            "windows": "floor-to-ceiling spanning full width of living and dining areas",
            "deck": "covered wraparound deck accessible from kitchen and primary bedroom",
        },
    },
    "front_fountain": {
        "type": "circular basin water fountain",
        "placement": "centered at front entrance",
        "driveway": "circular driveway from road to front door",
        "basin_diameter_ft": 12,
    },
    "landscaping": {
        "front_yard": "manicured lawn surrounding fountain feature",
        "rear_yard": "natural transition to lake edge with single-slip private dock",
        "left_side_yard": "perennial garden beds",
        "right_side_yard": "utility area screened by evergreen hedging",
    },
    "constraints": {
        "setback_compliance": True,
        "shoreline_no_disturbance_buffer_ft": 50,
        "materials": {
            "siding": "natural cedar wood siding",
            "roof": "metal standing-seam",
            "accent": "stone accent on front facade",
        },
        "sustainability": {
            "passive_solar": "rear lake-facing elevation oriented for passive solar gain",
            "insulation": "spray-foam throughout",
            "solar_prewiring": True,
        },
    },
}

FLOOR_PLAN = {
    "ground_floor": {
        "rooms": [
            {"name": "Foyer/Entry", "area_sqft": 120},
            {"name": "Open Kitchen", "area_sqft": 320},
            {"name": "Living Area", "area_sqft": 420},
            {"name": "Dining Area", "area_sqft": 240},
            {"name": "Home Office", "area_sqft": 180},
            {"name": "Half Bath", "area_sqft": 45},
            {"name": "Mudroom/Laundry", "area_sqft": 120},
            {"name": "2-Car Attached Garage", "area_sqft": 480},
        ],
        "total_sqft": 1925,
    },
    "upper_floor": {
        "rooms": [
            {"name": "Primary Bedroom Suite", "area_sqft": 480},
            {"name": "Primary Bathroom (en-suite)", "area_sqft": 120},
            {"name": "Primary Walk-in Closet", "area_sqft": 80},
            {"name": "Bedroom 2", "area_sqft": 220},
            {"name": "Bedroom 3", "area_sqft": 220},
            {"name": "Bedroom 4", "area_sqft": 200},
            {"name": "Full Bath 2", "area_sqft": 80},
            {"name": "Full Bath 3", "area_sqft": 80},
            {"name": "Upper Hall/Landing", "area_sqft": 195},
        ],
        "total_sqft": 1675,
        "notes": "Primary bedroom has direct access to covered wraparound deck via French doors",
    },
    "total_livable_sqft": 3800,
}

# ─── Flask Routes ─────────────────────────────────────────────────────────────

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    username = data.get("username", "").strip()
    password = data.get("password", "").strip()
    email = data.get("email", "").strip()

    if not username or not password or not email:
        return jsonify({"error": "username, password, and email are required"}), 400

    session = SessionLocal()
    try:
        existing = session.query(User).filter(
            (User.username == username) | (User.email == email)
        ).first()
        if existing:
            return jsonify({"error": "User already exists"}), 409

        user = User(
            username=username,
            password_hash=hash_password(password),
            email=email,
        )
        session.add(user)
        session.commit()
        return jsonify({"message": "User registered successfully", "username": username}), 201
    finally:
        session.close()


@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    username = data.get("username", "").strip()
    password = data.get("password", "").strip()

    if not username or not password:
        return jsonify({"error": "username and password are required"}), 400

    session = SessionLocal()
    try:
        user = session.query(User).filter(User.username == username).first()
        if not user or user.password_hash != hash_password(password):
            return jsonify({"error": "Invalid credentials"}), 401

        access_token = create_access_token(identity=username)
        return jsonify({
            "message": "Login successful",
            "access_token": access_token,
            "username": username,
        }), 200
    finally:
        session.close()


@app.route("/api/profile", methods=["GET"])
@jwt_required()
def profile():
    current_user = get_jwt_identity()
    session = SessionLocal()
    try:
        user = session.query(User).filter(User.username == current_user).first()
        if not user:
            return jsonify({"error": "User not found"}), 404
        return jsonify({
            "username": user.username,
            "email": user.email,
            "id": user.id,
        }), 200
    finally:
        session.close()


@app.route("/api/design", methods=["GET"])
def get_design():
    """Return the full architectural design specification."""
    return jsonify(ARCHITECTURAL_DESIGN), 200


@app.route("/api/design/floor-plan", methods=["GET"])
def get_floor_plan():
    """Return the floor plan details."""
    return jsonify(FLOOR_PLAN), 200


@app.route("/api/design/site", methods=["GET"])
def get_site_info():
    """Return site and orientation details."""
    return jsonify(ARCHITECTURAL_DESIGN["site"]), 200


@app.route("/api/design/sustainability", methods=["GET"])
def get_sustainability():
    """Return sustainability requirements."""
    return jsonify(ARCHITECTURAL_DESIGN["constraints"]["sustainability"]), 200


@app.route("/api/design/rooms", methods=["GET"])
def get_rooms():
    """Return room specifications."""
    return jsonify(ARCHITECTURAL_DESIGN["home_specifications"]["rooms"]), 200


@app.route("/api/design/materials", methods=["GET"])
def get_materials():
    """Return materials specifications."""
    return jsonify(ARCHITECTURAL_DESIGN["constraints"]["materials"]), 200


@app.route("/api/design/landscaping", methods=["GET"])
def get_landscaping():
    """Return landscaping details."""
    return jsonify(ARCHITECTURAL_DESIGN["landscaping"]), 200


@app.route("/api/design/fountain", methods=["GET"])
def get_fountain():
    """Return front fountain specifications."""
    return jsonify(ARCHITECTURAL_DESIGN["front_fountain"]), 200


@app.route("/api/network/normalize-host", methods=["POST"])
def normalize_host():
    """
    Utility endpoint: wraps IPv6 on input, returns unbracketed on output property.
    """
    data = request.get_json()
    if not data or "host" not in data:
        return jsonify({"error": "host field required"}), 400

    raw_host = data["host"]
    wrapped = normalize_ipv6_input(raw_host)
    unbracketed = normalize_ipv6_output(wrapped)

    return jsonify({
        "input": raw_host,
        "wrapped": wrapped,
        "host": unbracketed,
    }), 200


# ─── Resource Manager Example ─────────────────────────────────────────────────

class ResourceCollection:
    """Demonstrates explicit resource cleanup pattern."""

    def __init__(self):
        self._resources = []
        self._closed = False

    def add(self, resource):
        self._resources.append(resource)

    def close(self):
        if not self._closed:
            for resource in self._resources:
                if hasattr(resource, "close"):
                    resource.close()
            self._resources.clear()
            self._closed = True

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False


class DatabaseSessionManager:
    """Manages database sessions with explicit cleanup."""

    def __init__(self, session_factory):
        self._session_factory = session_factory
        self._sessions = []

    def get_session(self):
        session = self._session_factory()
        self._sessions.append(session)
        return session

    def close_all(self):
        for session in self._sessions:
            session.close()
        self._sessions.clear()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close_all()
        return False


# ─── Entry Point ──────────────────────────────────────────────────────────────

def create_app(database_url: str = None) -> Flask:
    """Application factory for testing."""
    if database_url:
        app.config["SQLALCHEMY_DATABASE_URI"] = database_url
        global engine, SessionLocal
        engine = create_engine(database_url, echo=False)
        SessionLocal = sessionmaker(bind=engine)

    init_db()
    return app


if __name__ == "__main__":
    import sys

    port = 5000
    host = "127.0.0.1"

    args = sys.argv[1:]
    for i, arg in enumerate(args):
        if arg == "--port" and i + 1 < len(args):
            port = int(args[i + 1])
        elif arg == "--host" and i + 1 < len(args):
            raw = args[i + 1]
            host = normalize_ipv6_output(normalize_ipv6_input(raw))

    init_db()
    print(f"Starting server on {host}:{port}")
    app.run(host=host, port=port, debug=False)
    sys.exit(0)