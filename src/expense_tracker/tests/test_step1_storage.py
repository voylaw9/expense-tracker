from expense_tracker.models import Expense
from expense_tracker.storage import load_data, save_data


def test_load_save_roundtrip(tmp_path, monkeypatch):
    data_path = tmp_path / "data.json"
    monkeypatch.setenv("EXPENSE_TRACKER_DATA", str(data_path))

    d = load_data()
    assert d["next_id"] == 1
    assert d["expenses"] == []

    e = Expense(id=d["next_id"], date="2025-09-01", description="Test", amount_cents=1234)
    d["expenses"].append(e.to_dict())
    d["next_id"] += 1
    save_data(d)

    d2 = load_data()
    assert d2["next_id"] == 2
    assert d2["expenses"][0]["description"] == "Test"
    assert d2["expenses"][0]["amount_cents"] == 1234
