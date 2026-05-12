"""In-memory fake TV. Lets us run the full pipeline with zero hardware."""
from __future__ import annotations

from typing import Any


class MockTV:
    name = "tv"

    _ACTIONS = {
        "power_on", "power_off",
        "volume_up", "volume_down", "volume_set",
        "mute", "unmute",
        "channel_set",
        "launch_app",
        "play", "pause", "next", "previous",
    }

    def __init__(self) -> None:
        self._on = False
        self._volume = 10
        self._muted = False
        self._channel = 1
        self._app: str | None = None
        self._playing = False

    def supports(self, action: str) -> bool:
        return action in self._ACTIONS

    def execute(self, action: str, params: dict[str, Any]) -> str:
        if action == "power_on":
            self._on = True
            return "[mock-tv] powered ON"
        if action == "power_off":
            self._on = False
            self._playing = False
            return "[mock-tv] powered OFF"

        if not self._on:
            # Auto-wake feels magical; keep it for the demo.
            self._on = True

        if action == "volume_up":
            self._volume = min(100, self._volume + 1)
            self._muted = False
            return f"[mock-tv] volume {self._volume}"
        if action == "volume_down":
            self._volume = max(0, self._volume - 1)
            return f"[mock-tv] volume {self._volume}"
        if action == "volume_set":
            level = int(params.get("level", self._volume))
            self._volume = max(0, min(100, level))
            self._muted = False
            return f"[mock-tv] volume set to {self._volume}"
        if action == "mute":
            self._muted = True
            return "[mock-tv] muted"
        if action == "unmute":
            self._muted = False
            return "[mock-tv] unmuted"
        if action == "channel_set":
            ch = int(params.get("channel", self._channel))
            self._channel = ch
            return f"[mock-tv] channel {ch}"
        if action == "launch_app":
            app = str(params.get("app", "")).lower() or "home"
            self._app = app
            self._playing = True
            return f"[mock-tv] launched app: {app}"
        if action == "play":
            self._playing = True
            return "[mock-tv] playing"
        if action == "pause":
            self._playing = False
            return "[mock-tv] paused"
        if action == "next":
            return "[mock-tv] next"
        if action == "previous":
            return "[mock-tv] previous"
        return f"[mock-tv] no-op for {action}"

    def state(self) -> dict[str, Any]:
        return {
            "on": self._on,
            "volume": self._volume,
            "muted": self._muted,
            "channel": self._channel,
            "app": self._app,
            "playing": self._playing,
        }
