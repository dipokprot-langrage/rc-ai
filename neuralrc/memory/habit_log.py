"""JSON-backed habit counter. Intentionally tiny; swap for SQLite/DuckDB later.

Writes are atomic (write-to-temp + replace) so an interrupted session won't
leave a half-written file. Bad/missing files are tolerated by resetting to an
empty log rather than crashing startup.
"""
from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Dict, Iterable


class HabitLog:
    def __init__(self, path: Path | str | None = None) -> None:
        self._path: Path | None = Path(path) if path else None
        self._data: Dict[str, Dict[str, int]] = {}
        self._load()

    # -- io --------------------------------------------------------------

    def _load(self) -> None:
        if not self._path or not self._path.exists():
            return
        try:
            raw = self._path.read_text()
            parsed = json.loads(raw) if raw.strip() else {}
            if not isinstance(parsed, dict):
                parsed = {}
        except (OSError, json.JSONDecodeError):
            parsed = {}
        # Defensive: ensure shape is Dict[str, Dict[str, int]].
        clean: Dict[str, Dict[str, int]] = {}
        for k, v in parsed.items():
            if isinstance(k, str) and isinstance(v, dict):
                clean[k] = {
                    str(a): int(c)
                    for a, c in v.items()
                    if isinstance(a, str) and isinstance(c, (int, float))
                }
        self._data = clean

    def _save(self) -> None:
        if not self._path:
            return
        self._path.parent.mkdir(parents=True, exist_ok=True)
        # Atomic write: dump to a temp file in the same directory, then replace.
        fd, tmp = tempfile.mkstemp(
            prefix=self._path.name + ".", dir=str(self._path.parent)
        )
        try:
            with os.fdopen(fd, "w") as f:
                json.dump(self._data, f, indent=2, sort_keys=True)
            os.replace(tmp, self._path)
        except OSError:
            # Best-effort cleanup; never let persistence take down the REPL.
            try:
                os.unlink(tmp)
            except OSError:
                pass

    # -- api -------------------------------------------------------------

    def increment(self, key: str, action: str) -> None:
        bucket = self._data.setdefault(key, {})
        bucket[action] = bucket.get(action, 0) + 1
        self._save()

    def counts(self, key: str) -> Dict[str, int]:
        return dict(self._data.get(key, {}))

    def all_keys(self) -> Iterable[str]:
        return list(self._data.keys())
