"""
Tiny key/value preferences store backed by a JSON file in `./data/`.

Used for things like the user's last-selected theme mode. Synchronous
(no async ceremony) since this is a desktop app.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Optional

from models.database import DB_DIR  # reuse the same data folder


def _prefs_path() -> Path:
    """`data/preferences.json` next to the SQLite database."""
    return DB_DIR / "preferences.json"


def _load() -> dict:
    path = _prefs_path()
    if not path.exists():
        return {}
    try:
        with path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError):
        return {}


def _save(data: dict) -> None:
    path = _prefs_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    with tmp.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------
def get(key: str, default: Optional[Any] = None) -> Any:
    return _load().get(key, default)


def set(key: str, value: Any) -> None:  # noqa: A001
    data = _load()
    data[key] = value
    _save(data)
