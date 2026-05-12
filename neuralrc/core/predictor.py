"""Behavioral prediction: learn habits from past actions.

Toy implementation: frequency-count per (user, location, hour_bucket, target).
Good enough to demonstrate the loop and make the CLI feel "smart". Replace
with a sequence model once there's real data to learn from.
"""
from __future__ import annotations

from collections import Counter

from .context import Context
from ..memory.habit_log import HabitLog


class HabitPredictor:
    def __init__(self, log: HabitLog) -> None:
        self._log = log

    # -- key design ------------------------------------------------------

    def _key(self, ctx: Context, target: str | None) -> str:
        return f"{ctx.user}|{ctx.location or '-'}|{ctx.hour_bucket}|{target or '-'}"

    def _keys_for_user(self, ctx: Context) -> list[str]:
        prefix = f"{ctx.user}|{ctx.location or '-'}|{ctx.hour_bucket}|"
        return [k for k in self._log.all_keys() if k.startswith(prefix)]

    # -- write -----------------------------------------------------------

    def record(self, ctx: Context, target: str | None, action: str) -> None:
        self._log.increment(self._key(ctx, target), action)

    # -- read ------------------------------------------------------------

    def suggest(
        self, ctx: Context, target: str | None = None
    ) -> tuple[str, int] | None:
        """Return (action, count) the user most often takes in this context.

        If ``target`` is None we aggregate across every device the user has
        controlled in this (user, location, time-of-day) bucket. This is what
        lets the CLI's bare ``:suggest`` command work even when we don't know
        which device the user is thinking about.

        Ties are broken deterministically by action name (alphabetical).
        """
        if target is not None:
            counts = self._log.counts(self._key(ctx, target))
        else:
            counts = Counter()
            for k in self._keys_for_user(ctx):
                counts.update(self._log.counts(k))

        if not counts:
            return None

        # Sort by (-count, action) so highest count wins and ties break
        # alphabetically — deterministic across runs.
        action, n = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0]
        return action, n
