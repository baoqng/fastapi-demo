# bloom-deps: fastapi==0.115.* sqlalchemy==2.* pydantic==2.* httpx==0.27.* uvicorn==0.30.* pytest==8.* pytest-asyncio==0.23.* anyio==4.*

from fastapi import FastAPI, HTTPException
from sqlalchemy import create_engine, Column, Integer, String, Float, Date, ForeignKey
from sqlalchemy.orm import DeclarativeBase, sessionmaker, relationship
from sqlalchemy.pool import StaticPool
from datetime import date
from typing import Optional
import sys

# --- Database setup ---

DATABASE_URL = "sqlite:///./app.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


# --- Models ---

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=True)

    invoices = relationship("Invoice", back_populates="user")


class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    amount = Column(Float, nullable=False)
    payment_status = Column(String, nullable=False, default="unpaid")
    due_date = Column(Date, nullable=True)
    description = Column(String, nullable=True)

    user = relationship("User", back_populates="invoices")


Base.metadata.create_all(bind=engine)

# --- FastAPI app ---

app = FastAPI()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


from fastapi import Depends
from sqlalchemy.orm import Session


@app.get("/users/{userId}/invoices")
def get_user_invoices(
    userId: int,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
):
    # Check user exists
    user = db.query(User).filter(User.id == userId).first()
    if user is None:
        raise HTTPException(
            status_code=404,
            detail={"error": "User not found", "userId": userId},
        )

    query = db.query(Invoice).filter(Invoice.user_id == userId)

    if status == "unpaid":
        query = query.filter(Invoice.payment_status == "unpaid")

    # Sort by due_date descending; handle NULLs by placing them last
    invoices = query.order_by(Invoice.due_date.desc().nulls_last()).all()

    result = []
    for inv in invoices:
        result.append(
            {
                "id": inv.id,
                "user_id": inv.user_id,
                "amount": inv.amount,
                "payment_status": inv.payment_status,
                "due_date": str(inv.due_date) if inv.due_date is not None else None,
                "description": inv.description,
            }
        )

    return result


# --- Entry point ---

if __name__ == "__main__":
    import uvicorn

    host = "127.0.0.1"
    port = 8000

    args = sys.argv[1:]
    for i, arg in enumerate(args):
        if arg == "--host" and i + 1 < len(args):
            host = args[i + 1]
        elif arg == "--port" and i + 1 < len(args):
            port = int(args[i + 1])

    uvicorn.run(str("app:app"), host=str(host), port=port, reload=False)
    sys.exit(0)