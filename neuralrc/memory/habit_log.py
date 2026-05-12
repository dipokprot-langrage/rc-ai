"""JSON-backed habit counter. Intentionally tiny; swap for SQLite/DuckDB later."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict


class HabitLog:
    def __init__(self, path: Path | str | None = None) -> None:
        self._path: Path | None = Path(path) if path else None
        self._data: Dict[str, Dict[str, int]] = {}
        self._load()

    def _load(self) -> None:
        if self._path and self._path.exists():
            try:
                self._data = json.loads(self._path.read_text())
            except json.JSONDecodeError:
                self._data = {}

    def _save(self) -> None:
        if not self._path:
            return
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._path.write_text(json.dumps(self._data, indent=2, sort_keys=True))

    def increment(self, key: str, action: str) -> None:
        bucket = self._data.setdefault(key, {})
        bucket[action] = bucket.get(action, 0) + 1
        self._save()

    def counts(self, key: str) -> Dict[str, int]:
        return dict(self._data.get(key, {}))
