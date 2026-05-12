"""Runtime context passed alongside intent to the policy layer."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class Context:
    """Everything the policy might want to know beyond the utterance itself."""

    now: datetime = field(default_factory=datetime.now)
    user: str = "default"
    location: str | None = None  # "living_room", "bedroom", ...
    device_states: dict[str, dict[str, Any]] = field(default_factory=dict)

    @property
    def hour_bucket(self) -> str:
        """Coarse time bucket used as a key for habit prediction."""
        h = self.now.hour
        if 5 <= h < 12:
            return "morning"
        if 12 <= h < 17:
            return "afternoon"
        if 17 <= h < 22:
            return "evening"
        return "night"
