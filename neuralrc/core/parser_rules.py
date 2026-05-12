"""Zero-dependency rule-based intent parser.

Good enough to drive the end-to-end demo. Replaceable by an LLM parser that
implements the same `parse` method.
"""
from __future__ import annotations

import re

from .intent import Intent

# (pattern, action, target, param_extractor)
# Order matters: first match wins.
_RULES: list[tuple[re.Pattern[str], str, str | None]] = [
    (re.compile(r"\b(turn\s+on|power\s+on|switch\s+on|wake)\b"), "power_on", None),
    (re.compile(r"\b(turn\s+off|power\s+off|switch\s+off|shutdown|sleep)\b"), "power_off", None),
    (re.compile(r"\b(louder|volume\s*up|turn\s+it\s+up)\b"), "volume_up", None),
    (re.compile(r"\b(quieter|volume\s*down|turn\s+it\s+down)\b"), "volume_down", None),
    (re.compile(r"\b(mute|silence)\b"), "mute", None),
    (re.compile(r"\b(unmute)\b"), "unmute", None),
    (re.compile(r"\b(next|skip)\b"), "next", None),
    (re.compile(r"\b(previous|prev|back)\b"), "previous", None),
    (re.compile(r"\b(play|resume)\b"), "play", None),
    (re.compile(r"\b(pause|stop)\b"), "pause", None),
]

_APP_RE = re.compile(
    r"\b(?:launch|open|start|play)?\s*"
    r"(netflix|youtube|prime|spotify|hulu|disney)\b",
    re.IGNORECASE,
)
_CHANNEL_RE = re.compile(r"\bchannel\s+(\d+)\b", re.IGNORECASE)
_VOLUME_SET_RE = re.compile(r"\b(?:volume|vol)\s+(?:to\s+)?(\d{1,3})\b", re.IGNORECASE)

_TARGETS = ("tv", "television", "lights", "light", "pc", "computer", "projector", "ac")


def _extract_target(text: str) -> str | None:
    for t in _TARGETS:
        if re.search(rf"\b{t}\b", text):
            # normalize synonyms
            if t == "television":
                return "tv"
            if t == "light":
                return "lights"
            if t == "computer":
                return "pc"
            return t
    return None


class RuleParser:
    """Default offline parser. Implements IntentParser protocol."""

    def parse(self, utterance: str) -> Intent:
        text = utterance.strip().lower()
        target = _extract_target(text)

        # Slot-first matches (more specific beats generic rules)
        m = _VOLUME_SET_RE.search(text)
        if m:
            return Intent(
                action="volume_set",
                target=target,
                params={"level": int(m.group(1))},
                raw=utterance,
                score=0.95,
            )

        m = _CHANNEL_RE.search(text)
        if m:
            return Intent(
                action="channel_set",
                target=target or "tv",
                params={"channel": int(m.group(1))},
                raw=utterance,
                score=0.95,
            )

        m = _APP_RE.search(text)
        if m:
            return Intent(
                action="launch_app",
                target=target or "tv",
                params={"app": m.group(1).lower()},
                raw=utterance,
                score=0.9,
            )

        for pattern, action, fixed_target in _RULES:
            if pattern.search(text):
                return Intent(
                    action=action,
                    target=fixed_target or target,
                    raw=utterance,
                    score=0.8,
                )

        return Intent(action="unknown", target=target, raw=utterance, score=0.0)
