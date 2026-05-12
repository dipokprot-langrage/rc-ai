"""Intent representation and parser interface."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol


@dataclass
class Intent:
    """Structured intent produced by an IntentParser.

    action:   canonical verb, e.g. "power_on", "volume_up", "launch_app"
    target:   device hint, e.g. "tv", "lights", None if unspecified
    params:   extra slots, e.g. {"app": "netflix"} or {"level": 11}
    raw:      original utterance
    score:    parser confidence in [0, 1]
    """

    action: str
    target: str | None = None
    params: dict[str, Any] = field(default_factory=dict)
    raw: str = ""
    score: float = 1.0


class IntentParser(Protocol):
    """Pluggable: rule-based today, LLM-backed tomorrow."""

    def parse(self, utterance: str) -> Intent: ...
