"""End-to-end tests for the CLI pipeline.

Each test gets its own tmp_path-backed habit log so there is no cross-test
bleed. The entry point is always ``NeuralRC.handle(utterance)`` which exercises
parser + policy + adapter + predictor in one call.
"""
from __future__ import annotations

from neuralrc.server.app import NeuralRC
from neuralrc.core.parser_rules import RuleParser


# -- helpers ------------------------------------------------------------


def _app(tmp_path):
    return NeuralRC.default(storage=tmp_path / "habits.json")


# -- happy path ---------------------------------------------------------


def test_power_on_and_volume(tmp_path):
    app = _app(tmp_path)

    assert app.handle("turn on the tv").action == "power_on"
    assert app.handle("make it louder").action == "volume_up"

    d = app.handle("volume 30")
    assert d.ok and d.action == "volume_set"
    assert app.states()["tv"]["volume"] == 30


def test_launch_app(tmp_path):
    app = _app(tmp_path)
    d = app.handle("netflix")
    assert d.ok and d.action == "launch_app"
    assert app.states()["tv"]["app"] == "netflix"


# -- phrasing regressions (the big bug class from the first iteration) ---


def test_turn_the_tv_off(tmp_path):
    app = _app(tmp_path)
    app.handle("turn on the tv")
    d = app.handle("turn the tv off")
    assert d.ok and d.action == "power_off"
    assert app.states()["tv"]["on"] is False


def test_turn_down_the_volume(tmp_path):
    app = _app(tmp_path)
    app.handle("turn on the tv")
    d = app.handle("turn down the volume")
    assert d.ok and d.action == "volume_down"


def test_set_volume_to(tmp_path):
    app = _app(tmp_path)
    d = app.handle("set the volume to 42")
    assert d.ok and d.action == "volume_set"
    assert app.states()["tv"]["volume"] == 42


def test_change_the_channel_to(tmp_path):
    app = _app(tmp_path)
    d = app.handle("change the channel to 11")
    assert d.ok and d.action == "channel_set"
    assert app.states()["tv"]["channel"] == 11


def test_app_variants(tmp_path):
    app = _app(tmp_path)
    assert app.handle("put on prime video").params["app"] == "prime"
    assert app.handle("disney+").params["app"] == "disney"


def test_case_insensitive(tmp_path):
    app = _app(tmp_path)
    assert app.handle("TURN ON THE TV").action == "power_on"
    assert app.handle("Netflix").action == "launch_app"


# -- error handling -----------------------------------------------------


def test_unknown_utterance(tmp_path):
    app = _app(tmp_path)
    d = app.handle("asdfghjkl")
    assert not d.ok
    assert "didn't understand" in d.message


def test_empty_utterance(tmp_path):
    app = _app(tmp_path)
    d = app.handle("   ")
    assert not d.ok


def test_parser_exception_is_contained(tmp_path):
    """A broken parser must not take down handle()."""
    app = _app(tmp_path)

    class Boom:
        def parse(self, _):
            raise RuntimeError("kaboom")

    app._parser = Boom()  # type: ignore[attr-defined]
    d = app.handle("anything")
    assert not d.ok and d.action == "unknown"


# -- prediction ---------------------------------------------------------


def test_suggest_after_repetition(tmp_path):
    app = _app(tmp_path)
    for _ in range(3):
        app.handle("turn on the tv")
    app.handle("netflix")

    # targeted suggestion
    targeted = app.suggest("tv")
    assert targeted is not None and targeted.startswith("power_on")

    # untargeted suggestion aggregates across devices — this was broken
    # in v0.1 and is the headline fix.
    aggregated = app.suggest()
    assert aggregated is not None and aggregated.startswith("power_on")


def test_suggest_deterministic_tie_break(tmp_path):
    app = _app(tmp_path)
    # two actions tied at 1 occurrence each — must pick alphabetically.
    app.handle("play")
    app.handle("pause")
    s = app.suggest("tv")
    assert s is not None and s.startswith("pause")


def test_habit_log_persists_across_instances(tmp_path):
    storage = tmp_path / "habits.json"
    a1 = NeuralRC.default(storage=storage)
    a1.handle("turn on the tv")
    a1.handle("turn on the tv")

    a2 = NeuralRC.default(storage=storage)
    s = a2.suggest("tv")
    assert s is not None and "power_on" in s and "2x" in s


# -- parser unit tests --------------------------------------------------


def test_rule_parser_extracts_targets():
    p = RuleParser()
    assert p.parse("turn on the television").target == "tv"
    assert p.parse("turn off the lamp").target == "lights"
    assert p.parse("wake the computer").target == "pc"
