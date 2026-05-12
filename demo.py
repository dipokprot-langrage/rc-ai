"""Non-interactive demo. Feeds a canned script through NeuralRC."""
from __future__ import annotations

import tempfile
from pathlib import Path

from neuralrc.server.app import NeuralRC


SCRIPT = [
    "turn on the tv",
    "make it louder",
    "volume 25",
    "netflix",
    "channel 7",
    "mute",
    "asdfghjkl",
]


def main() -> None:
    with tempfile.TemporaryDirectory() as td:
        app = NeuralRC.default(storage=Path(td) / "habits.json")
        for line in SCRIPT:
            d = app.handle(line)
            flag = "ok " if d.ok else "err"
            print(f"[{flag}] > {line:<24} -> {d.message}")
        print("\nFinal TV state:", app.states()["tv"])
        print("Suggestion:    ", app.suggest("tv"))


if __name__ == "__main__":
    main()
