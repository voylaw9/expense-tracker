from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional, Tuple


def default_data_path() -> Path:
    """Resolve the data path every time (respects EXPENSE_TRACKER_DATA and ~)."""
    return Path(os.environ.get("EXPENSE_TRACKER_DATA", "~/.expense_tracker/data.json")).expanduser()


def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def _atomic_write_json(path: Path, data: Dict[str, Any]) -> None:
    ensure_parent(path)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, sort_keys=True)
        f.write("\n")
    os.replace(tmp, path)  # atomic on POSIX


def load_data(path: Optional[Path] = None) -> Dict[str, Any]:
    path = path or default_data_path()
    if not path.exists():
        return {"next_id": 1, "expenses": []}
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data: Dict[str, Any], path: Optional[Path] = None) -> None:
    path = path or default_data_path()
    _atomic_write_json(path, data)


def get_paths() -> Tuple[Path, Path]:
    """Return (data_dir, data_file) for convenience."""
    p = default_data_path()
    return (p.parent, p)
