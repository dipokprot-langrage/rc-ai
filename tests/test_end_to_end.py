"""Smoke tests that exercise the full CLI pipeline minus stdin."""
from __future__ import annotations

from neuralrc.server.app import NeuralRC


def _app(tmp_path):
    return NeuralRC.default(storage=tmp_path / "habits.json")


def test_power_on_and_volume(tmp_path):
    app = _app(tmp_path)

    d = app.handle("turn on the tv")
    assert d.ok and d.action == "power_on"

    d = app.handle("make it louder")
    assert d.ok and d.action == "volume_up"

    d = app.handle("volume 30")
    assert d.ok and d.action == "volume_set"
    assert app.states()["tv"]["volume"] == 30


def test_launch_app(tmp_path):
    app = _app(tmp_path)
    d = app.handle("netflix")
    assert d.ok
    assert d.action == "launch_app"
    assert app.states()["tv"]["app"] == "netflix"


def test_unknown_utterance(tmp_path):
    app = _app(tmp_path)
    d = app.handle("asdfghjkl")
    assert not d.ok
    assert "didn't understand" in d.message


def test_suggest_after_repetition(tmp_path):
    app = _app(tmp_path)
    for _ in range(3):
        app.handle("turn on the tv")
    app.handle("netflix")
    suggestion = app.suggest("tv")
    assert suggestion is not None
    # power_on was recorded 3 times, launch_app once
    assert suggestion.startswith("power_on")
