# bloom-deps: fastapi==0.100.* pydantic==2.* httpx==0.24.* uvicorn==0.23.* python-dateutil==2.8.*

import sys
from datetime import date
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

app = FastAPI()


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------

def luhn_check(number: str) -> bool:
    """Return True if *number* (digits only) passes the Luhn algorithm."""
    digits = [int(d) for d in number]
    odd_digits = digits[-1::-2]
    even_digits = digits[-2::-2]
    total = sum(odd_digits)
    for d in even_digits:
        total += sum(divmod(d * 2, 10))
    return total % 10 == 0


def infer_card_type(card_number: str) -> str:
    """Infer card network from card-number prefix."""
    if card_number.startswith("34") or card_number.startswith("37"):
        return "amex"
    if card_number.startswith("4"):
        return "visa"
    first_two = int(card_number[:2]) if len(card_number) >= 2 else 0
    if 51 <= first_two <= 55:
        return "mastercard"
    first_four = int(card_number[:4]) if len(card_number) >= 4 else 0
    if 2221 <= first_four <= 2720:
        return "mastercard"
    if card_number.startswith("6011") or card_number.startswith("65"):
        return "discover"
    first_three = int(card_number[:3]) if len(card_number) >= 3 else 0
    if 644 <= first_three <= 649:
        return "discover"
    return "unknown"


def validate_card_number(value: Any) -> str | None:
    """Return error string or None if valid."""
    if not isinstance(value, str):
        return "card_number must be a string"
    digits = value.replace(" ", "").replace("-", "")
    if not digits.isdigit():
        return "card_number must contain only digits"
    if not (13 <= len(digits) <= 19):
        return "card_number must be between 13 and 19 digits"
    if not luhn_check(digits):
        return "card_number failed Luhn check"
    return None


def validate_expiry(month: Any, year: Any) -> dict[str, str]:
    """Return dict of field-name → error for month/year failures."""
    errors: dict[str, str] = {}
    today = date.today()

    try:
        m = int(month)
    except (TypeError, ValueError):
        errors["expiry_month"] = "expiry_month must be an integer"
        m = None

    try:
        y = int(year)
    except (TypeError, ValueError):
        errors["expiry_year"] = "expiry_year must be an integer"
        y = None

    if m is not None and not (1 <= m <= 12):
        errors["expiry_month"] = "expiry_month must be between 1 and 12"
        m = None

    if m is not None and y is not None:
        # Card is valid through the end of the expiry month
        if (y, m) < (today.year, today.month):
            errors["expiry_month"] = "card is expired"
            errors["expiry_year"] = "card is expired"

    return errors


def validate_cvv(cvv: Any, card_number: str | None) -> str | None:
    """Return error string or None if valid."""
    if not isinstance(cvv, str):
        cvv = str(cvv) if cvv is not None else ""
    if not cvv.isdigit():
        return "cvv must contain only digits"
    card_type = infer_card_type(card_number) if card_number else "unknown"
    expected_length = 4 if card_type == "amex" else 3
    if len(cvv) != expected_length:
        return f"cvv must be {expected_length} digits for {card_type} cards"
    return None


def validate_cardholder_name(value: Any) -> str | None:
    """Return error string or None if valid."""
    if not isinstance(value, str) or not value.strip():
        return "cardholder_name must be a non-empty string"
    return None


# ---------------------------------------------------------------------------
# Request / response models
# ---------------------------------------------------------------------------

class ChargeRequest(BaseModel):
    card_number: Any = None
    expiry_month: Any = None
    expiry_year: Any = None
    cvv: Any = None
    cardholder_name: Any = None
    amount: Any = None
    currency: str = "USD"


class ChargeResponse(BaseModel):
    status: str
    charge_id: str


# ---------------------------------------------------------------------------
# Fake charge implementation (replace with real processor integration)
# ---------------------------------------------------------------------------

async def process_charge(card_number: str, amount: float, currency: str) -> str:
    """Simulate a successful charge and return a charge ID."""
    # In production this would call a payment processor SDK / HTTP API.
    import uuid
    return f"ch_{uuid.uuid4().hex[:16]}"


# ---------------------------------------------------------------------------
# Endpoint
# ---------------------------------------------------------------------------

@app.post("/charge")
async def charge(request: Request) -> JSONResponse:
    try:
        body: dict[str, Any] = await request.json()
    except Exception:
        return JSONResponse(
            status_code=422,
            content={"error": "invalid_json", "fields": {}},
        )

    card_number_raw: Any = body.get("card_number")
    expiry_month_raw: Any = body.get("expiry_month")
    expiry_year_raw: Any = body.get("expiry_year")
    cvv_raw: Any = body.get("cvv")
    cardholder_name_raw: Any = body.get("cardholder_name")

    field_errors: dict[str, str] = {}

    # --- card_number ---
    cn_error = validate_card_number(card_number_raw)
    if cn_error:
        field_errors["card_number"] = cn_error

    # Derive clean digits for downstream checks (even if there's an error we
    # try our best so that CVV type inference still works when possible).
    clean_card_number: str | None = None
    if isinstance(card_number_raw, str):
        digits_only = card_number_raw.replace(" ", "").replace("-", "")
        if digits_only.isdigit() and (13 <= len(digits_only) <= 19):
            clean_card_number = digits_only

    # --- expiry ---
    expiry_errors = validate_expiry(expiry_month_raw, expiry_year_raw)
    field_errors.update(expiry_errors)

    # --- cvv ---
    cvv_error = validate_cvv(cvv_raw, clean_card_number)
    if cvv_error:
        field_errors["cvv"] = cvv_error

    # --- cardholder_name ---
    name_error = validate_cardholder_name(cardholder_name_raw)
    if name_error:
        field_errors["cardholder_name"] = name_error

    if field_errors:
        return JSONResponse(
            status_code=422,
            content={
                "error": "card_validation_failed",
                "fields": field_errors,
            },
        )

    # --- All validation passed — attempt the charge ---
    try:
        amount = float(body.get("amount", 0))
        currency = str(body.get("currency", "USD"))
        charge_id = await process_charge(
            card_number=str(clean_card_number),
            amount=amount,
            currency=currency,
        )
    except Exception as exc:
        return JSONResponse(
            status_code=502,
            content={"error": "charge_failed", "detail": str(exc)},
        )

    return JSONResponse(
        status_code=200,
        content={"status": "success", "charge_id": charge_id},
    )


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn

    host = "127.0.0.1"
    port = 8000

    args = sys.argv[1:]
    if "--host" in args:
        host = args[args.index("--host") + 1]
    if "--port" in args:
        port = int(args[args.index("--port") + 1])

    uvicorn.run("app:app", host=host, port=port, reload=False)