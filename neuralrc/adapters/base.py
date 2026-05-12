"""Device adapter interface. Every protocol (IR, MQTT, HDMI-CEC, HTTP, ...)
implements this contract. The core never imports protocol code directly."""
from __future__ import annotations

from typing import Any, Protocol


class DeviceAdapter(Protocol):
    name: str

    def supports(self, action: str) -> bool: ...

    def execute(self, action: str, params: dict[str, Any]) -> str:
        """Perform the action. Return a human-readable status string."""
        ...

    def state(self) -> dict[str, Any]: ...
