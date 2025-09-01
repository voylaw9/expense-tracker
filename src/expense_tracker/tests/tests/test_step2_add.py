from expense_tracker.logic import add_expense, parse_amount_to_cents
from expense_tracker.storage import load_data, save_data


def test_add_expense_increments_id(tmp_path, monkeypatch):
    monkeypatch.setenv("EXPENSE_TRACKER_DATA", str(tmp_path / "data.json"))
    d = load_data()
    amt = parse_amount_to_cents("12.50")
    exp = add_expense(
        d, description="Lunch", amount_cents=amt, date_iso="2025-09-01", category="Food"
    )
    assert exp.id == 1
    save_data(d)
    d2 = load_data()
    assert d2["next_id"] == 2
    assert d2["expenses"][0]["description"] == "Lunch"
    assert d2["expenses"][0]["category"] == "Food"
