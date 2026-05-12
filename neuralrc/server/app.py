"""Orchestrator: wires parser + policy + predictor + adapters."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from ..adapters.base import DeviceAdapter
from ..adapters.mock_tv import MockTV
from ..core.context import Context
from ..core.intent import IntentParser
from ..core.parser_rules import RuleParser
from ..core.policy import Decision, Policy
from ..core.predictor import HabitPredictor
from ..memory.habit_log import HabitLog


class NeuralRC:
    def __init__(
        self,
        parser: IntentParser,
        policy: Policy,
        predictor: HabitPredictor,
        user: str = "default",
        location: str | None = None,
    ) -> None:
        self._parser = parser
        self._policy = policy
        self._predictor = predictor
        self._user = user
        self._location = location

    @classmethod
    def default(cls, storage: Path | str | None = None) -> "NeuralRC":
        """Factory for the demo setup: rule parser + mock TV + JSON habit log."""
        storage_path = Path(storage) if storage else Path.home() / ".neuralrc" / "habits.json"

        policy = Policy(default_target="tv")
        policy.register("tv", MockTV())

        predictor = HabitPredictor(HabitLog(storage_path))
        return cls(RuleParser(), policy, predictor)

    # ------------------------------------------------------------------ public

    def register(self, name: str, adapter: DeviceAdapter) -> None:
        self._policy.register(name, adapter)

    def handle(self, utterance: str) -> Decision:
        ctx = Context(user=self._user, location=self._location)
        intent = self._parser.parse(utterance)
        decision = self._policy.decide(intent, ctx)
        if decision.ok:
            self._predictor.record(ctx, decision.device, decision.action)
        return decision

    def suggest(self, target: str | None = None) -> str | None:
        ctx = Context(user=self._user, location=self._location)
        result = self._predictor.suggest(ctx, target)
        if not result:
            return None
        action, count = result
        return f"{action} (seen {count}x in this context)"

    def states(self) -> dict[str, dict[str, Any]]:
        # Access internal map on the Policy for the CLI :state command.
        return {name: dev.state() for name, dev in self._policy._devices.items()}  # noqa: SLF001
