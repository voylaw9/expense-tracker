from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any

@dataclass
class Expense:
    id: str
    date: str            # YYYY-MM-DD
    description: str
    amount_cents: int    # store integer cents
    category: Optional[str] = None

def expense_to_dict(e: "Expense") -> Dict[str, Any]:
    return asdict(e)
