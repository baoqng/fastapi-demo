# bloom-deps: fastapi==0.115.* pydantic==2.* uvicorn==0.30.* httpx==0.27.*

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import date
from typing import List, Optional

app = FastAPI()


class Invoice(BaseModel):
    id: int
    user_id: int
    amount: float
    due_date: date
    paid: bool


class User(BaseModel):
    id: int
    name: str


USERS: dict[int, User] = {
    1: User(id=1, name="Alice"),
    2: User(id=2, name="Bob"),
    3: User(id=3, name="Charlie"),
}

INVOICES: list[Invoice] = [
    Invoice(id=1, user_id=1, amount=100.00, due_date=date(2024, 1, 15), paid=False),
    Invoice(id=2, user_id=1, amount=200.00, due_date=date(2024, 3, 10), paid=True),
    Invoice(id=3, user_id=1, amount=150.00, due_date=date(2024, 2, 20), paid=False),
    Invoice(id=4, user_id=2, amount=300.00, due_date=date(2024, 4, 5), paid=False),
    Invoice(id=5, user_id=2, amount=250.00, due_date=date(2024, 1, 25), paid=True),
    Invoice(id=6, user_id=3, amount=400.00, due_date=date(2024, 5, 1), paid=False),
    Invoice(id=7, user_id=3, amount=350.00, due_date=date(2024, 3, 30), paid=False),
]


@app.get("/users/{user_id}/invoices/unpaid", response_model=List[Invoice])
async def get_unpaid_invoices(user_id: int) -> List[Invoice]:
    if user_id not in USERS:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")

    unpaid = [
        invoice
        for invoice in INVOICES
        if invoice.user_id == user_id and not invoice.paid
    ]

    unpaid.sort(key=lambda inv: inv.due_date, reverse=True)

    return unpaid


@app.get("/users/{user_id}", response_model=User)
async def get_user(user_id: int) -> User:
    if user_id not in USERS:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")
    return USERS[user_id]


@app.get("/users", response_model=List[User])
async def list_users() -> List[User]:
    return list(USERS.values())


if __name__ == "__main__":
    import sys
    import uvicorn

    host = "127.0.0.1"
    port = 8000

    args = sys.argv[1:]
    for i, arg in enumerate(args):
        if arg == "--host" and i + 1 < len(args):
            host = args[i + 1]
        elif arg == "--port" and i + 1 < len(args):
            port = int(args[i + 1])

    uvicorn.run(app, host=str(host), port=port)