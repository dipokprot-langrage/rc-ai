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
> turn down the volume
[mock-tv] volume 9
> set volume to 25
[mock-tv] volume set to 25
> play netflix
[mock-tv] launched app: netflix
> change the channel to 7
[mock-tv] channel 7
> :suggest tv
NeuralRC thinks you want: power_on on tv (seen 1x in this context)
> turn the tv off
[mock-tv] powered OFF
```

## Architecture

- `core/` — intent parser, context, habit predictor, policy
- `adapters/` — one per device/protocol (start: mock_tv)
- `memory/` — habit log (JSON on disk, atomic writes)
- `interfaces/` — CLI now, voice/gesture/REST later
- `server/` — orchestrator wiring the pieces together

Intent parsing is pluggable via `IntentParser`. The default is rule-based and offline.
Swap in an LLM-backed parser by implementing the same interface.

## Run tests

```bash
pip install -e ".[dev]"
pytest
```

Or without pytest installed:

```bash
python run_tests.py
```
