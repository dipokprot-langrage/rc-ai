"""Interactive text REPL. Replace/augment with voice or gesture later."""
from __future__ import annotations

import sys

from ..server.app import NeuralRC


HELP = """\
NeuralRC - type what you want in plain English.
Examples:
  turn on the tv            turn the tv off
  make it louder            turn down the volume
  volume 25                 set volume to 40
  channel 7                 change the channel to 11
  play netflix              pause
  mute / unmute
Special commands:
  :state          show current device state
  :devices        list registered devices
  :suggest [dev]  ask NeuralRC what it thinks you want now
  :help           this message
  :quit           exit
"""


def main() -> int:
    app = NeuralRC.default()
    print("NeuralRC v0.2 - type ':help' for commands, ':quit' to exit.")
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
                states = app.states()
                if not states:
                    print("(no devices registered)")
                for name, state in states.items():
                    print(f"{name}: {state}")
                continue
            if line == ":devices":
                names = app.device_names()
                print("devices:", ", ".join(names) if names else "(none)")
                continue
            if line.startswith(":suggest"):
                parts = line.split(maxsplit=1)
                target = parts[1].strip() if len(parts) > 1 else None
                s = app.suggest(target)
                print(
                    f"NeuralRC thinks you want: {s}"
                    if s
                    else "Not enough history yet."
                )
                continue
            if line.startswith(":"):
                print(f"unknown command: {line} (try :help)")
                continue

            decision = app.handle(line)
            prefix = "" if decision.ok else "! "
            print(f"{prefix}{decision.message}")
    except KeyboardInterrupt:
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
