from pathlib import Path

def test_storage_roundtrip(tmp_path, monkeypatch):
    # Use a temp file via env override
    monkeypatch.setenv("EXPENSE_TRACKER_FILE", str(tmp_path / "data.json"))

    from expense_tracker import storage, models

    # New file should read as empty list
    assert storage.read_all() == []

    # Write one expense and read it back
    e = models.Expense(
        id=storage.generate_id(),
        date="2025-09-01",
        description="Test",
        amount_cents=1234,
    )
    items = [models.expense_to_dict(e)]
    storage.write_all(items)
    assert storage.read_all() == items

def test_generate_id_unique():
    from expense_tracker.storage import generate_id
    ids = {generate_id() for _ in range(1000)}
    assert len(ids) == 1000
    assert all(len(i) >= 8 for i in ids)
