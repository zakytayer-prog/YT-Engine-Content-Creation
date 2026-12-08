# YouTube Shorts Cinema Engine

A niche-agnostic, multi-language (`LTR` & `RTL`) automated YouTube Shorts production and auditing pipeline built in Python, Pillow, NumPy, and FFmpeg.

Designed to turn any channel config + episode JSON into **trailer-grade 9:16 cinema Shorts** (`-14 LUFS`, `$0` 2.5D motion layers, `<= 2.5s` snap-zoom cuts, synced foley, kinetic captions, `.srt`, and `schedule_pack.csv/.md`) while enforcing **The TN Blueprint** pre-render quality gate.

## Features

- **The TN Blueprint (`engine/tn_blueprint.py`):** Pre-render gatekeeper that validates `1–3` thumbnail hook words, zero title-word overlap, mobile safe-zone focal coordinates (`x=90..860, y=280..1350`), `0.0s–3.0s` Beat 1 payoff, `2.0s–3.0s` first whip-whoosh/cut, and `<= 3.0s` max pattern-interrupt gaps.
- **Zero-Cost 2.5D Cinema Renderer (`engine/cinema_renderer.py`):** Cubic ease-out snap-zooms, 4-frame directional whip-pan motion blur, flash-cut impacts, optional animated rain streaks, flickering warm/cold light, foreground bokeh parallax, 35mm film grain, dust motes, Topic Stamp Pill, and shadow-scrimmed kinetic captions (`LTR` and `RTL` via HarfBuzz/Raqm).
- **Audio Mastering (`engine/audio_master.py`):** Silence removal + tempo tightening, dynamic voice-over music ducking, 50/50 CTA music dip, synced whip-whooshes, sub-bass booms, electronic lock-on SFX, and two-pass `-14 LUFS` `loudnorm`.
- **Schedule & Engagement Exporter (`engine/exporter.py`):** Generates `.srt` subtitles plus `schedule_pack.csv` and `schedule_pack.md` with timezone-converted publish windows, `#tags`, and binary pinned-comment prompts.
- **72-Hour Audit Triage (`engine/audit_rules.py`):** Evaluates Studio exports against `Stayed to watch %`, `Average % viewed`, and `Views` after 72 hours to flag `UNLIST_AND_REDO`, `HOOK_SWAP`, `REPACKAGE`, or `CLONE_AND_EXPAND`.

## Requirements

- Python `3.10+`
- `ffmpeg` installed and on `PATH`
- `Pillow` compiled with `libraqm` (required for `RTL` Arabic/connected scripts)
- `numpy`

```bash
pip install -r requirements.txt
```

## Quickstart

1. Copy `channels/template_channel.json` to `channels/my_channel.json` and set your brand name, palette, font paths, and timezone.
2. Add your 9:16 scene images/videos, voiceover `.wav` files, and background music track, then define your episodes in `episodes/my_batch.json` (see `episodes/sample_batch.json`).
3. Run the pipeline:

```bash
python run_batch.py --channel channels/my_channel.json --episodes episodes/my_batch.json
```

4. Run the 72-hour audit triage on a Studio CSV export:

```bash
python -m engine.audit_rules --csv path/to/studio_export.csv
```

## Repository Structure

```text
yt-shorts-cinema-engine/
├── run_batch.py
├── requirements.txt
├── .gitignore
├── README.md
├── channels/
│   └── template_channel.json
├── episodes/
│   └── sample_batch.json
└── engine/
    ├── __init__.py
    ├── tn_blueprint.py
    ├── audio_master.py
    ├── cinema_renderer.py
    ├── exporter.py
    └── audit_rules.py
```
