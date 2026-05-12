"""Behavioral prediction: learn habits from past actions.

Toy implementation: frequency-count per (user, location, hour_bucket, target).
Enough to demonstrate the loop. Replace with a sequence model later.
"""
from __future__ import annotations

from .context import Context
from ..memory.habit_log import HabitLog


class HabitPredictor:
    def __init__(self, log: HabitLog) -> None:
        self._log = log

    def _key(self, ctx: Context, target: str | None) -> str:
        return f"{ctx.user}|{ctx.location or '-'}|{ctx.hour_bucket}|{target or '-'}"

    def record(self, ctx: Context, target: str | None, action: str) -> None:
        self._log.increment(self._key(ctx, target), action)

    def suggest(self, ctx: Context, target: str | None = None) -> tuple[str, int] | None:
        """Return (action, count) the user most often takes in this context, or None."""
        counts = self._log.counts(self._key(ctx, target))
        if not counts:
            return None
        action, n = max(counts.items(), key=lambda kv: kv[1])
        return action, n
