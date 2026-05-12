"""Tiny zero-dep test runner so we can verify the pipeline without pytest.

Discovers every ``test_*`` function in ``tests.test_end_to_end``, runs each
in an isolated tmp dir, and reports pass/fail. Delete once pytest is
available in the environment.
"""
from __future__ import annotations

import inspect
import sys
import tempfile
import traceback
from pathlib import Path

from tests import test_end_to_end as module


def _needs_tmp_path(fn) -> bool:
    return "tmp_path" in inspect.signature(fn).parameters


def run() -> int:
    tests = [
        (name, fn)
        for name, fn in vars(module).items()
        if name.startswith("test_") and callable(fn)
    ]
    tests.sort(key=lambda kv: kv[0])

    failures = 0
    for name, fn in tests:
        try:
            if _needs_tmp_path(fn):
                with tempfile.TemporaryDirectory() as td:
                    fn(Path(td))
            else:
                fn()
            print(f"ok   {name}")
        except AssertionError:
            failures += 1
            print(f"FAIL {name}")
            traceback.print_exc()
        except Exception:
            failures += 1
            print(f"ERR  {name}")
            traceback.print_exc()

    print(f"\n{len(tests) - failures}/{len(tests)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(run())
