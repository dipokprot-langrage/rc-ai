"""Interactive text REPL. Replace/augment with voice or gesture later."""
from __future__ import annotations

import sys

from ..server.app import NeuralRC


HELP = """\
NeuralRC - type what you want in plain English.
Examples:
  turn on the tv
  volume 25
  netflix
  channel 7
  mute
Special commands:
  :state     show current device state
  :suggest   ask NeuralRC what it thinks you want now
  :help      this message
  :quit      exit
"""


def main() -> int:
    app = NeuralRC.default()
    print("NeuralRC v0.1 - type ':help' for commands, ':quit' to exit.")
    try:
        while True:
            try:
                line = input("> ").strip()
            except EOFError:
                print()
                break
            if not line:
                continue
            if line in (":q", ":quit", ":exit"):
                break
            if line == ":help":
                print(HELP)
                continue
            if line == ":state":
                for name, state in app.states().items():
                    print(f"{name}: {state}")
                continue
            if line == ":suggest":
                s = app.suggest()
                print(f"NeuralRC thinks you want: {s}" if s else "Not enough history yet.")
                continue

            decision = app.handle(line)
            print(decision.message)
    except KeyboardInterrupt:
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
