from expense_tracker.logic import (
    add_expense,
    delete_expense,
    list_expenses,
    parse_amount_to_cents,
    update_expense,
)
from expense_tracker.storage import load_data, save_data


def test_update_and_delete(tmp_path, monkeypatch):
    monkeypatch.setenv("EXPENSE_TRACKER_DATA", str(tmp_path / "data.json"))
    d = load_data()
    e = add_expense(
        d, description="Coffee", amount_cents=parse_amount_to_cents("3.00"), date_iso="2025-09-01"
    )
    save_data(d)

    d = load_data()
    upd = update_expense(
        d, e.id, description="Flat white", amount_cents=parse_amount_to_cents("3.50")
    )
    assert upd and upd.description == "Flat white" and upd.amount_cents == 350
    save_data(d)

    d = load_data()
    assert delete_expense(d, e.id) is True
    save_data(d)
    assert not list_expenses(load_data())
