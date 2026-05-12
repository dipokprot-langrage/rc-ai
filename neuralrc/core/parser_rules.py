"""Zero-dependency rule-based intent parser.

Good enough to drive the end-to-end demo. Replaceable by an LLM parser that
implements the same `parse` method.

Design notes:
- Slot-filling regexes (volume N, channel N, app names) run first because they
  are more specific than the bare-action rules.
- Bare-action rules use small "phrase" helpers so that natural filler words
  ("turn the tv off", "turn down the volume") still match. This is the single
  biggest usability win over the original iteration.
"""
from __future__ import annotations

import re

from .intent import Intent


# A short run of filler words the user might put between a verb and its
# preposition, e.g. "turn <the tv> off" or "turn <down> the volume".
# Kept tight (<=3 words, no digits) so we don't cross clause boundaries.
_FILLER = r"(?:\s+\w+){0,3}\s+"


def _phrase(verb: str, particle: str) -> str:
    """Build 'verb [filler] particle' | 'verb particle' alternation."""
    return rf"\b{verb}{_FILLER}{particle}\b|\b{verb}\s+{particle}\b"


# (regex, canonical action, fixed target-or-None)
# Order matters: first match wins. Keep power_off before power_on-ish verbs
# that could be ambiguous, and unmute before mute (word-boundaries protect us
# anyway, but this makes intent obvious).
_RULES: list[tuple[re.Pattern[str], str, str | None]] = [
    (re.compile(_phrase("turn", "off") + r"|" + _phrase("shut", "off") +
                r"|\b(power\s+off|switch\s+off|shutdown|shut\s+down|go\s+to\s+sleep)\b"),
     "power_off", None),
    (re.compile(_phrase("turn", "on") + r"|" + _phrase("switch", "on") +
                r"|\b(power\s+on|wake(?:\s+up)?)\b"),
     "power_on", None),

    (re.compile(r"\b(louder|volume\s*up|vol\s*up|crank\s+it)\b|" +
                _phrase("turn", "up")),
     "volume_up", None),
    (re.compile(r"\b(quieter|volume\s*down|vol\s*down)\b|" +
                _phrase("turn", "down")),
     "volume_down", None),

    (re.compile(r"\bunmute\b"), "unmute", None),
    (re.compile(r"\b(mute|silence|shush)\b"), "mute", None),

    (re.compile(r"\b(next|skip(?:\s+ahead)?|forward)\b"), "next", None),
    (re.compile(r"\b(previous|prev|go\s+back)\b"), "previous", None),
    (re.compile(r"\b(play|resume|continue)\b"), "play", None),
    (re.compile(r"\b(pause|stop)\b"), "pause", None),
]

_APP_RE = re.compile(
    r"\b(?:launch|open|start|put\s+on|play)?\s*"
    r"(netflix|youtube|prime(?:\s*video)?|spotify|hulu|disney(?:\+)?|hbo)\b",
    re.IGNORECASE,
)
_CHANNEL_RE = re.compile(
    r"\b(?:channel|chan|ch)(?:\s+(?:to|number))?\s+(\d{1,4})\b",
    re.IGNORECASE,
)
_VOLUME_SET_RE = re.compile(
    r"\b(?:volume|vol)(?:\s+(?:to|at|on))?\s+(\d{1,3})\b"
    r"|\bset\s+(?:the\s+)?(?:volume|vol)\s+(?:to\s+)?(\d{1,3})\b",
    re.IGNORECASE,
)

_TARGETS: tuple[tuple[str, str], ...] = (
    # (matched form, canonical name)
    ("television", "tv"),
    ("tv", "tv"),
    ("projector", "projector"),
    ("lights", "lights"),
    ("light", "lights"),
    ("lamp", "lights"),
    ("pc", "pc"),
    ("computer", "pc"),
    ("laptop", "pc"),
    ("ac", "ac"),
    ("a/c", "ac"),
    ("air\\s+conditioner", "ac"),
)


def _extract_target(text: str) -> str | None:
    for pattern, canonical in _TARGETS:
        if re.search(rf"\b{pattern}\b", text):
            return canonical
    return None


def _app_from_match(match: re.Match[str]) -> str:
    """Normalize app variants like 'prime video' -> 'prime', 'disney+' -> 'disney'."""
    raw = match.group(1).lower()
    raw = re.sub(r"\s+", "", raw)
    if raw.startswith("prime"):
        return "prime"
    if raw.startswith("disney"):
        return "disney"
    return raw


class RuleParser:
    """Default offline parser. Implements the IntentParser protocol."""

    def parse(self, utterance: str) -> Intent:
        if not isinstance(utterance, str):
            return Intent(action="unknown", raw=str(utterance), score=0.0)

        text = utterance.strip().lower()
        if not text:
            return Intent(action="unknown", raw=utterance, score=0.0)

        target = _extract_target(text)

        # Slot-first matches (more specific beats generic rules).
        m = _VOLUME_SET_RE.search(text)
        if m:
            # The regex has two capture groups; exactly one fires per match.
            level = int(m.group(1) or m.group(2))
            return Intent(
                action="volume_set",
                target=target,
                params={"level": level},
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
                params={"app": _app_from_match(m)},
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
