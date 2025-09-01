from expense_tracker.logic import (
    add_expense,
    list_expenses,
    parse_amount_to_cents,
    total_cents_for_month,
)
from expense_tracker.storage import load_data, save_data


def test_total_cents_for_month(tmp_path, monkeypatch):
    monkeypatch.setenv("EXPENSE_TRACKER_DATA", str(tmp_path / "data.json"))
    d = load_data()
    add_expense(
        d, description="A", amount_cents=parse_amount_to_cents("10.00"), date_iso="2025-08-05"
    )
    add_expense(
        d, description="B", amount_cents=parse_amount_to_cents("5.00"), date_iso="2025-09-01"
    )
    save_data(d)
    exps = list_expenses(load_data())
    assert total_cents_for_month(exps, 8, 2025) == 1000
    assert total_cents_for_month(exps, 9, 2025) == 500
