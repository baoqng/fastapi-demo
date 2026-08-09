# bloom-deps: flask==3.* flask-jwt-extended==4.* pyjwt==2.* pytest==8.* pytest-flask==1.* werkzeug==3.* sqlalchemy==2.*

import os
import sys
import json
import re
from datetime import datetime, timedelta, timezone
from dataclasses import dataclass, field, asdict
from typing import Optional, List, Dict, Any
from pathlib import Path

from flask import Flask, jsonify, request
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity,
)
from sqlalchemy import create_engine, Column, Integer, String, Float, Text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


# ---------------------------------------------------------------------------
# IPv6 helpers
# ---------------------------------------------------------------------------

def wrap_ipv6(address: str) -> str:
    """Wrap an IPv6 address in brackets if not already wrapped."""
    address = address.strip()
    if ":" in address and not address.startswith("["):
        return f"[{address}]"
    return address


def unwrap_ipv6(address: str) -> str:
    """Strip brackets from an IPv6 address."""
    address = address.strip()
    if address.startswith("[") and address.endswith("]"):
        return address[1:-1]
    return address


# ---------------------------------------------------------------------------
# Database models
# ---------------------------------------------------------------------------

class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(80), unique=True, nullable=False)
    password_hash = Column(String(256), nullable=False)
    email = Column(String(120), unique=True, nullable=False)


class ArchitecturalDesign(Base):
    __tablename__ = "architectural_designs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    style = Column(String(100), nullable=False)
    lot_acres = Column(Float, nullable=False)
    total_sqft = Column(Float, nullable=False)
    description = Column(Text, nullable=True)
    owner_id = Column(Integer, nullable=False)


class Room(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, autoincrement=True)
    design_id = Column(Integer, nullable=False)
    floor = Column(Integer, nullable=False)
    name = Column(String(100), nullable=False)
    sqft = Column(Float, nullable=False)
    description = Column(Text, nullable=True)


class Material(Base):
    __tablename__ = "materials"

    id = Column(Integer, primary_key=True, autoincrement=True)
    design_id = Column(Integer, nullable=False)
    category = Column(String(100), nullable=False)
    name = Column(String(200), nullable=False)
    specification = Column(Text, nullable=True)


# ---------------------------------------------------------------------------
# Data classes for architectural elements
# ---------------------------------------------------------------------------

@dataclass
class SitePlan:
    lot_acres: float
    lot_shape: str
    rear_boundary: str
    setback_front_ft: float
    primary_orientation: str
    driveway_type: str
    fountain_diameter_ft: float
    fountain_style: str
    rear_yard_features: List[str] = field(default_factory=list)
    optional_features: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def __str__(self) -> str:
        return json.dumps(self.to_dict(), indent=2)


@dataclass
class FloorPlan:
    floor: int
    total_sqft: float
    rooms: List[Dict[str, Any]] = field(default_factory=list)

    def add_room(self, name: str, sqft: float, description: str = "") -> None:
        self.rooms.append({"name": name, "sqft": sqft, "description": description})

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def __str__(self) -> str:
        return json.dumps(self.to_dict(), indent=2)


@dataclass
class Elevation:
    orientation: str  # front, rear, north, south
    style: str
    siding_material: str
    roof_type: str
    window_style: str
    notable_features: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def __str__(self) -> str:
        return json.dumps(self.to_dict(), indent=2)


@dataclass
class MaterialsSchedule:
    exterior: Dict[str, str] = field(default_factory=dict)
    roofing: Dict[str, str] = field(default_factory=dict)
    windows_doors: Dict[str, str] = field(default_factory=dict)
    interior: Dict[str, str] = field(default_factory=dict)
    landscape: Dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def __str__(self) -> str:
        return json.dumps(self.to_dict(), indent=2)


@dataclass
class ArchitecturalPackage:
    site_plan: SitePlan
    ground_floor_plan: FloorPlan
    upper_floor_plan: FloorPlan
    front_elevation: Elevation
    rear_elevation: Elevation
    materials_schedule: MaterialsSchedule
    name: str = "Modern Farmhouse — Lakefront Design"
    style: str = "Modern Farmhouse"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "style": self.style,
            "site_plan": self.site_plan.to_dict(),
            "ground_floor_plan": self.ground_floor_plan.to_dict(),
            "upper_floor_plan": self.upper_floor_plan.to_dict(),
            "front_elevation": self.front_elevation.to_dict(),
            "rear_elevation": self.rear_elevation.to_dict(),
            "materials_schedule": self.materials_schedule.to_dict(),
        }

    def __str__(self) -> str:
        return json.dumps(self.to_dict(), indent=2)


# ---------------------------------------------------------------------------
# Design factory
# ---------------------------------------------------------------------------

def build_lakefront_farmhouse() -> ArchitecturalPackage:
    # Site plan
    site = SitePlan(
        lot_acres=2.0,
        lot_shape="rectangular",
        rear_boundary="lake",
        setback_front_ft=80.0,
        primary_orientation="south-facing toward lake",
        driveway_type="straight paved",
        fountain_diameter_ft=6.0,
        fountain_style="classical tiered stone basin",
        rear_yard_features=[
            "covered rear porch/deck spanning full home width",
            "lawn grading gently to lake edge",
        ],
        optional_features=["boat dock (not detailed in this phase)"],
    )

    # Ground floor
    gf = FloorPlan(floor=1, total_sqft=1700.0)
    gf.add_room("Open Kitchen", 340.0, "Island kitchen with lake-facing window view")
    gf.add_room("Dining Area", 220.0, "Adjacent to kitchen, opens to rear porch via glass doors")
    gf.add_room("Living Room", 380.0, "Lake-facing glass sliding doors, fireplace feature wall")
    gf.add_room("Bedroom 1 / Guest Suite", 180.0, "Ground floor bedroom with full en-suite bath")
    gf.add_room("Full Bath", 80.0, "Guest/bedroom bath on ground floor")
    gf.add_room("Mudroom", 120.0, "Entry from garage, built-in storage cubbies")
    gf.add_room("Laundry Room", 80.0, "Adjacent to mudroom, utility sink")
    gf.add_room("Foyer / Entry", 120.0, "Front entry with views through to rear glass")
    gf.add_room("Covered Rear Porch / Deck", 180.0, "Full-width, structural posts, outdoor dining")

    # Upper floor
    uf = FloorPlan(floor=2, total_sqft=1400.0)
    uf.add_room("Primary Suite", 480.0, "Lake-view balcony, walk-in closet, spa bath")
    uf.add_room("Primary Bath", 140.0, "Soaking tub, walk-in shower, double vanity")
    uf.add_room("Walk-in Closet", 80.0, "Custom shelving, attached to primary suite")
    uf.add_room("Primary Balcony", 120.0, "Cantilevered, faces lake, black metal railing")
    uf.add_room("Bedroom 2", 200.0, "Secondary bedroom with closet")
    uf.add_room("Bedroom 3", 180.0, "Secondary bedroom with closet")
    uf.add_room("Shared Full Bath", 100.0, "Serves bedrooms 2 and 3")
    uf.add_room("Upper Hall / Landing", 100.0, "Open railing overlooking entry foyer")

    # Front elevation
    front_elev = Elevation(
        orientation="front",
        style="Modern Farmhouse",
        siding_material="board-and-batten vertical siding, painted white",
        roof_type="standing seam metal, dark charcoal",
        window_style="black-frame double-hung and picture windows",
        notable_features=[
            "covered front porch with tapered square columns",
            "symmetrical façade with central entry door",
            "attached 2-car garage to the north (left) side",
            "straight paved driveway with circular fountain island",
            "low native plantings flanking the fountain",
        ],
    )

    # Rear elevation
    rear_elev = Elevation(
        orientation="rear",
        style="Modern Farmhouse",
        siding_material="board-and-batten vertical siding, painted white",
        roof_type="standing seam metal, dark charcoal",
        window_style="black-frame floor-to-ceiling glass panels and sliding doors",
        notable_features=[
            "full-width covered porch/deck at ground level",
            "cantilevered upper balcony off primary suite",
            "expansive glass wall opening to lake views",
            "black metal balcony railing",
            "recessed outdoor lighting under porch soffit",
        ],
    )

    # Materials schedule
    mats = MaterialsSchedule(
        exterior={
            "siding": "board-and-batten vertical cedar siding, painted SW Alabaster",
            "trim": "smooth-finish LP SmartSide trim, painted SW Iron Ore",
            "foundation_wrap": "painted CMU with horizontal board form texture",
            "garage_door": "black steel carriage-style door",
        },
        roofing={
            "material": "standing seam metal roof panels",
            "color": "Charcoal Gray (Kynar finish)",
            "gutters": "K-style aluminum, matte black",
            "fascia": "painted wood or aluminum-clad, Iron Ore",
        },
        windows_doors={
            "windows": "black aluminum-clad wood frame, double-pane low-E glass",
            "exterior_doors": "black steel fiberglass entry door with sidelights",
            "rear_sliding_doors": "black aluminum multi-panel sliding glass doors",
            "screens": "retractable solar shades on rear porch openings",
        },
        interior={
            "flooring_main": "white oak engineered hardwood, 5-inch plank",
            "flooring_wet": "large-format porcelain tile (12x24), matte finish",
            "kitchen_counters": "quartz slab, Calacatta-style veining",
            "kitchen_cabinets": "shaker style, painted Navy Blue lower / White upper",
            "bathroom_tile": "subway tile walls, hex mosaic floor",
            "interior_doors": "solid core, painted black hardware",
            "trim_baseboard": "tall painted MDF baseboard and casing",
            "ceiling": "smooth drywall, painted white; exposed beam accents in living",
            "fireplace": "plaster surround with black steel insert",
            "stair_railing": "black metal open railing, white oak treads",
        },
        landscape={
            "driveway": "brushed concrete or asphalt with concrete border",
            "fountain": "classical tiered stone basin, natural limestone, 6 ft diameter",
            "fountain_surround": "landscaped island, river pebble mulch",
            "lawn": "Kentucky bluegrass or fescue blend",
            "plantings_front": "low native shrubs: switchgrass, coneflower, boxwood accent",
            "rear_lawn": "graded to lake edge, sodded fescue",
            "porch_decking": "composite decking boards, weathered gray",
        },
    )

    return ArchitecturalPackage(
        site_plan=site,
        ground_floor_plan=gf,
        upper_floor_plan=uf,
        front_elevation=front_elev,
        rear_elevation=rear_elev,
        materials_schedule=mats,
    )


# ---------------------------------------------------------------------------
# Flask application
# ---------------------------------------------------------------------------

def create_app(database_url: str = "sqlite:///:memory:") -> Flask:
    app = Flask(__name__)
    app.config["JWT_SECRET_KEY"] = os.environ.get(
        "JWT_SECRET_KEY", "dev-secret-change-in-production"
    )
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=1)
    app.config["SQLALCHEMY_DATABASE_URL"] = database_url
    app.config["TESTING"] = False

    jwt = JWTManager(app)

    # Setup database
    engine = create_engine(database_url, echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    app.config["DB_ENGINE"] = engine
    app.config["DB_SESSION_FACTORY"] = SessionLocal

    def get_session() -> Session:
        return SessionLocal()

    # -------------------------------------------------------------------
    # Auth routes
    # -------------------------------------------------------------------

    @app.route("/api/auth/register", methods=["POST"])
    def register():
        data = request.get_json(silent=True) or {}
        username = data.get("username", "").strip()
        password = data.get("password", "").strip()
        email = data.get("email", "").strip()

        if not username or not password or not email:
            return jsonify({"error": "username, password, and email are required"}), 400

        session = get_session()
        try:
            existing = session.query(User).filter(User.username == username).first()
            if existing:
                return jsonify({"error": "username already exists"}), 409

            from werkzeug.security import generate_password_hash
            new_user = User(
                username=username,
                password_hash=generate_password_hash(password),
                email=email,
            )
            session.add(new_user)
            session.commit()
            session.refresh(new_user)
            user_id = new_user.id
            return jsonify({"message": "user created", "user_id": user_id}), 201
        finally:
            session.close()

    @app.route("/api/auth/login", methods=["POST"])
    def login():
        data = request.get_json(silent=True) or {}
        username = data.get("username", "").strip()
        password = data.get("password", "").strip()

        if not username or not password:
            return jsonify({"error": "username and password are required"}), 400

        session = get_session()
        try:
            from werkzeug.security import check_password_hash
            user = session.query(User).filter(User.username == username).first()
            if not user or not check_password_hash(user.password_hash, password):
                return jsonify({"error": "invalid credentials"}), 401

            token = create_access_token(identity=str(user.id))
            return jsonify({"access_token": token, "user_id": user.id}), 200
        finally:
            session.close()

    @app.route("/api/auth/profile", methods=["GET"])
    @jwt_required()
    def profile():
        user_id = int(get_jwt_identity())
        session = get_session()
        try:
            user = session.query(User).filter(User.id == user_id).first()
            if not user:
                return jsonify({"error": "user not found"}), 404
            return jsonify({"user_id": user.id, "username": user.username, "email": user.email}), 200
        finally:
            session.close()

    # -------------------------------------------------------------------
    # Design routes
    # -------------------------------------------------------------------

    @app.route("/api/designs/lakefront-farmhouse", methods=["GET"])
    def get_lakefront_farmhouse():
        pkg = build_lakefront_farmhouse()
        return jsonify(pkg.to_dict()), 200

    @app.route("/api/designs/site-plan", methods=["GET"])
    def get_site_plan():
        pkg = build_lakefront_farmhouse()
        return jsonify(pkg.site_plan.to_dict()), 200

    @app.route("/api/designs/floor-plans", methods=["GET"])
    def get_floor_plans():
        pkg = build_lakefront_farmhouse()
        return jsonify({
            "ground_floor": pkg.ground_floor_plan.to_dict(),
            "upper_floor": pkg.upper_floor_plan.to_dict(),
        }), 200

    @app.route("/api/designs/elevations", methods=["GET"])
    def get_elevations():
        pkg = build_lakefront_farmhouse()
        return jsonify({
            "front": pkg.front_elevation.to_dict(),
            "rear": pkg.rear_elevation.to_dict(),
        }), 200

    @app.route("/api/designs/materials", methods=["GET"])
    def get_materials():
        pkg = build_lakefront_farmhouse()
        return jsonify(pkg.materials_schedule.to_dict()), 200

    @app.route("/api/designs/summary", methods=["GET"])
    def get_summary():
        pkg = build_lakefront_farmhouse()
        gf_total = sum(r["sqft"] for r in pkg.ground_floor_plan.rooms)
        uf_total = sum(r["sqft"] for r in pkg.upper_floor_plan.rooms)
        return jsonify({
            "name": pkg.name,
            "style": pkg.style,
            "lot_acres": pkg.site_plan.lot_acres,
            "ground_floor_sqft": gf_total,
            "upper_floor_sqft": uf_total,
            "total_sqft": gf_total + uf_total,
            "bedrooms": 3,
            "full_baths": 3,
            "garage_bays": 2,
        }), 200

    @app.route("/api/designs/save", methods=["POST"])
    @jwt_required()
    def save_design():
        user_id = int(get_jwt_identity())
        pkg = build_lakefront_farmhouse()
        session = get_session()
        try:
            design = ArchitecturalDesign(
                name=pkg.name,
                style=pkg.style,
                lot_acres=pkg.site_plan.lot_acres,
                total_sqft=pkg.ground_floor_plan.total_sqft + pkg.upper_floor_plan.total_sqft,
                description=str(pkg.site_plan),
                owner_id=user_id,
            )
            session.add(design)
            session.flush()

            all_rooms = []
            for room_data in pkg.ground_floor_plan.rooms:
                r = Room(
                    design_id=design.id,
                    floor=1,
                    name=room_data["name"],
                    sqft=room_data["sqft"],
                    description=room_data.get("description", ""),
                )
                all_rooms.append(r)
                session.add(r)

            for room_data in pkg.upper_floor_plan.rooms:
                r = Room(
                    design_id=design.id,
                    floor=2,
                    name=room_data["name"],
                    sqft=room_data["sqft"],
                    description=room_data.get("description", ""),
                )
                all_rooms.append(r)
                session.add(r)

            all_materials = []
            mats_dict = pkg.materials_schedule.to_dict()
            for category, entries in mats_dict.items():
                if isinstance(entries, dict):
                    for mat_name, spec in entries.items():
                        m = Material(
                            design_id=design.id,
                            category=category,
                            name=mat_name,
                            specification=str(spec),
                        )
                        all_materials.append(m)
                        session.add(m)

            session.commit()
            design_id = design.id
            room_count = len(all_rooms)
            material_count = len(all_materials)

            # Explicit cleanup of collections before closing session
            for r in all_rooms:
                session.expunge(r) if r in session else None
            for m in all_materials:
                session.expunge(m) if m in session else None

            return jsonify({
                "message": "design saved",
                "design_id": design_id,
                "rooms_saved": room_count,
                "materials_saved": material_count,
            }), 201
        finally:
            session.close()

    @app.route("/api/designs/saved", methods=["GET"])
    @jwt_required()
    def list_saved_designs():
        user_id = int(get_jwt_identity())
        session = get_session()
        try:
            designs = session.query(ArchitecturalDesign).filter(
                ArchitecturalDesign.owner_id == user_id
            ).all()
            result = []
            for d in designs:
                result.append({
                    "id": d.id,
                    "name": d.name,
                    "style": d.style,
                    "lot_acres": d.lot_acres,
                    "total_sqft": d.total_sqft,
                })
            return jsonify({"designs": result, "count": len(result)}), 200
        finally:
            session.close()

    # -------------------------------------------------------------------
    # Networking/host helpers (IPv6 support)
    # -------------------------------------------------------------------

    @app.route("/api/network/host-info", methods=["POST"])
    def host_info():
        data = request.get_json(silent=True) or {}
        raw_host = str(data.get("host", ""))
        port = data.get("port", 80)

        # Wrap IPv6 on input for connection string construction
        wrapped = wrap_ipv6(raw_host)
        connection_string = f"{wrapped}:{port}"

        # Strip brackets for output property
        clean_