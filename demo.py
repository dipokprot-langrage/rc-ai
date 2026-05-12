"""Non-interactive demo. Feeds a canned script through NeuralRC so you can
see the pipeline working end-to-end without typing anything."""
from __future__ import annotations

import tempfile
from pathlib import Path

from neuralrc.server.app import NeuralRC


SCRIPT = [
    "turn on the tv",
    "make it louder",
    "turn down the volume",
    "set volume to 25",
    "play netflix",
    "change the channel to 7",
    "mute",
    "turn the tv off",
    "asdfghjkl",
]


def main() -> None:
    with tempfile.TemporaryDirectory() as td:
        app = NeuralRC.default(storage=Path(td) / "habits.json")
        for line in SCRIPT:
            d = app.handle(line)
            flag = "ok " if d.ok else "err"
            print(f"[{flag}] > {line:<28} -> {d.message}")
        print("\nFinal TV state:", app.states()["tv"])
        print("Suggestion (tv):", app.suggest("tv"))
        print("Suggestion (any):", app.suggest())


if __name__ == "__main__":
    main()
