# NeuralRC

AI-powered universal remote control. Instead of `Human → Button → Device`, NeuralRC is
`Human Intent → AI Understanding → Device Action`.

This repo is an early skeleton: a thin end-to-end slice (CLI → intent parser → mock TV)
with pluggable adapters so real devices (IR, MQTT, HDMI-CEC, HTTP) can be added without
changing the core.

## Quick start

```bash
pip install -e .
neuralrc
```

Example session:

```
> turn on the tv
[mock-tv] powered ON
> make it louder
[mock-tv] volume 11
> netflix
[mock-tv] launched app: netflix
> suggest
NeuralRC thinks you want: power_on (seen 1x at this time of day)
```

## Architecture

- `core/` — intent parser, context, habit predictor, policy
- `adapters/` — one per device/protocol (start: mock_tv)
- `memory/` — habit log (JSON on disk)
- `interfaces/` — CLI now, voice/gesture/REST later
- `server/` — orchestrator wiring the pieces together

Intent parsing is pluggable via `IntentParser`. The default is rule-based and offline.
Swap in an LLM-backed parser by implementing the same interface.

## Run tests

```bash
pip install -e ".[dev]"
pytest
```
