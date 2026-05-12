"""Maps a parsed Intent (+ context) onto a concrete device adapter call."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping

from ..adapters.base import DeviceAdapter
from .context import Context
from .intent import Intent


@dataclass
class Decision:
    """Result of policy evaluation."""

    device: str
    action: str
    params: dict[str, Any] = field(default_factory=dict)
    ok: bool = False
    message: str = ""


class Policy:
    """Routes intents to adapters.

    Devices are registered by logical name ("tv", "lights", ...). If the intent
    has no target, the policy falls back to the configured default target, or
    to the single registered device when there is only one.
    """

    def __init__(self, default_target: str | None = None) -> None:
        self._devices: dict[str, DeviceAdapter] = {}
        self._default_target = default_target

    # -- configuration ---------------------------------------------------

    def register(self, name: str, adapter: DeviceAdapter) -> None:
        self._devices[name] = adapter

    def devices(self) -> Mapping[str, DeviceAdapter]:
        """Read-only view of registered devices, for callers that need to
        introspect state (e.g. the CLI's :state command)."""
        return dict(self._devices)

    # -- core ------------------------------------------------------------

    def _resolve_target(self, intent: Intent) -> str | None:
        if intent.target and intent.target in self._devices:
            return intent.target
        if self._default_target and self._default_target in self._devices:
            return self._default_target
        if len(self._devices) == 1:
            return next(iter(self._devices))
        return None

    def decide(self, intent: Intent, ctx: Context) -> Decision:
        if intent.action == "unknown":
            return Decision(
                device="",
                action="unknown",
                ok=False,
                message=f"I didn't understand: {intent.raw!r}",
            )

        target = self._resolve_target(intent)
        if target is None:
            return Decision(
                device="",
                action=intent.action,
                params=dict(intent.params),
                ok=False,
                message="No device matched this intent.",
            )

        adapter = self._devices[target]
        if not adapter.supports(intent.action):
            return Decision(
                device=target,
                action=intent.action,
                params=dict(intent.params),
                ok=False,
                message=f"{target} doesn't support action {intent.action!r}",
            )

        try:
            message = adapter.execute(intent.action, intent.params)
        except Exception as exc:  # adapter bug shouldn't crash the REPL
            return Decision(
                device=target,
                action=intent.action,
                params=dict(intent.params),
                ok=False,
                message=f"{target} failed to execute {intent.action!r}: {exc}",
            )

        return Decision(
            device=target,
            action=intent.action,
            params=dict(intent.params),
            ok=True,
            message=message,
        )
