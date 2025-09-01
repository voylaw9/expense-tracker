from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import Any, Dict, List, Optional

from .models import Expense


def today_iso() -> str:
    return date.today().isoformat()


def parse_amount_to_cents(text: str) -> int:
    d = Decimal(text).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    cents = int(d * 100)
    if cents <= 0:
        raise ValueError("amount must be > 0")
    return cents


def format_cents(cents: int) -> str:
    pounds = Decimal(cents) / Decimal(100)
    return f"£{pounds:,.2f}"


def add_expense(
    data: Dict[str, Any],
    *,
    description: str,
    amount_cents: int,
    date_iso: Optional[str] = None,
    category: Optional[str] = None,
) -> Expense:
    date_iso = date_iso or today_iso()
    new_id = int(data.get("next_id", 1))
    exp = Expense(
        id=new_id,
        date=date_iso,
        description=description,
        amount_cents=amount_cents,
        category=category,
    )
    data.setdefault("expenses", []).append(exp.to_dict())
    data["next_id"] = new_id + 1
    return exp


def list_expenses(data: Dict[str, Any]) -> List[Expense]:
    return [Expense.from_dict(e) for e in data.get("expenses", [])]


def find_expense_index(data: Dict[str, Any], expense_id: int) -> int:
    for i, e in enumerate(data.get("expenses", [])):
        if int(e["id"]) == expense_id:
            return i
    return -1


def update_expense(
    data: Dict[str, Any],
    expense_id: int,
    *,
    description: Optional[str] = None,
    amount_cents: Optional[int] = None,
    date_iso: Optional[str] = None,
    category: Optional[str] = None,
) -> Optional[Expense]:
    idx = find_expense_index(data, expense_id)
    if idx < 0:
        return None
    e = data["expenses"][idx]
    if description is not None:
        e["description"] = description
    if amount_cents is not None:
        e["amount_cents"] = amount_cents
    if date_iso is not None:
        e["date"] = date_iso
    if category is not None:
        e["category"] = category
    data["expenses"][idx] = e
    return Expense.from_dict(e)


def delete_expense(data: Dict[str, Any], expense_id: int) -> bool:
    idx = find_expense_index(data, expense_id)
    if idx < 0:
        return False
    data["expenses"].pop(idx)
    return True


def total_cents(expenses: List[Expense]) -> int:
    return sum(e.amount_cents for e in expenses)


def total_cents_for_month(expenses: List[Expense], month: int, year: int) -> int:
    prefix = f"{year:04d}-{month:02d}-"
    return sum(e.amount_cents for e in expenses if e.date.startswith(prefix))
