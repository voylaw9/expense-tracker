from expense_tracker.logic import add_expense, list_expenses, parse_amount_to_cents, total_cents
from expense_tracker.storage import load_data, save_data


def test_total_cents(tmp_path, monkeypatch):
    monkeypatch.setenv("EXPENSE_TRACKER_DATA", str(tmp_path / "data.json"))
    d = load_data()
    add_expense(
        d, description="A", amount_cents=parse_amount_to_cents("1.00"), date_iso="2025-01-01"
    )
    add_expense(
        d, description="B", amount_cents=parse_amount_to_cents("2.00"), date_iso="2025-01-02"
    )
    save_data(d)
    total = total_cents(list_expenses(load_data()))
    assert total == 300
