import json
import os
import tempfile
import uuid
from pathlib import Path
from typing import Any, Dict, List

ENV_FILE = "EXPENSE_TRACKER_FILE"

def get_data_file() -> Path:
    override = os.environ.get(ENV_FILE)
    if override:
        return Path(override)
    return Path.home() / ".expense_tracker" / "data.json"

def _ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

def read_all() -> List[Dict[str, Any]]:
    path = get_data_file()
    if not path.exists():
        _ensure_parent(path)
        return []
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError(f"Corrupt data file: {path}") from e
    if not isinstance(data, list):
        raise ValueError("Data file must contain a list.")
    return data

def write_all(items: List[Dict[str, Any]]) -> None:
    path = get_data_file()
    _ensure_parent(path)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".data.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(items, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        try:
            if os.path.exists(tmp):
                os.unlink(tmp)
        except OSError:
            pass

def generate_id() -> str:
    # short unique ID for CLI convenience
    return uuid.uuid4().hex[:8]
