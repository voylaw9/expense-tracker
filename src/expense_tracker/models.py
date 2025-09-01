from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any


@dataclass(frozen=True, slots=True)
class Expense:
    id: int
    date: str  # ISO YYYY-MM-DD
    description: str
    amount_cents: int
    category: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "Expense":
        return Expense(
            id=int(d["id"]),
            date=str(d["date"]),
            description=str(d["description"]),
            amount_cents=int(d["amount_cents"]),
            category=d.get("category"),
        )
