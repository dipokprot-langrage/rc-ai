"""Tiny zero-dep test runner so we can verify the pipeline without pytest.

Delete once pytest is available.
"""
from __future__ import annotations

import sys
import tempfile
import traceback
from pathlib import Path

from tests import test_end_to_end as t


def run():
    failures = 0
    tests = [
        t.test_power_on_and_volume,
        t.test_launch_app,
        t.test_unknown_utterance,
        t.test_suggest_after_repetition,
    ]
    for fn in tests:
        with tempfile.TemporaryDirectory() as td:
            try:
                fn(Path(td))
                print(f"ok   {fn.__name__}")
            except AssertionError:
                failures += 1
                print(f"FAIL {fn.__name__}")
                traceback.print_exc()
            except Exception:
                failures += 1
                print(f"ERR  {fn.__name__}")
                traceback.print_exc()
    print(f"\n{len(tests) - failures}/{len(tests)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(run())
