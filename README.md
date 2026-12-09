# YouTube Shorts Cinema Engine (`V1.2`)

A niche-agnostic, multi-language (`LTR` & `RTL`) automated YouTube Shorts production and auditing pipeline built in Python, Pillow, NumPy, and FFmpeg.

Designed to turn any channel config + episode JSON into **trailer-grade 9:16 cinema Shorts** (`-14 LUFS`, `$0` 2.5D motion layers, `<= 2.5s` snap-zoom cuts, synced foley, clause-snapped kinetic captions, `.srt`, and `schedule_pack.csv/.md`) while enforcing **The TN Blueprint** pre-render quality gate.

## Features

- **The TN Blueprint & Automated Hashtag Titles (`engine/tn_blueprint.py`):**
  - Deterministically formats V1.2 titles as `#lead_tag [Hook] #shorts` via channel `lead_hashtag_rules` (`format_v12_title` / `pick_lead_hashtag`).
  - Validates `1–3` thumbnail hook words, `#`-safe zero title-word overlap, mobile safe-zone focal coordinates (`x=90..860, y=280..1350`), `0.0s–3.0s` Beat 1 payoff, `2.0s–3.0s` first whip-whoosh/cut, and `<= 3.0s` max pattern-interrupt gaps.
- **Zero-Cost 2.5D Cinema Renderer (`engine/cinema_renderer.py`):**
  - Supports both static 9:16 images and animated `.mp4`/`.mov` host/avatar clips (`30fps`, `1440x2560`).
  - Cubic ease-out snap-zooms, 4-frame directional whip-pan motion blur, flash-cut impacts, `loop` closer grading, optional animated rain streaks, foreground bokeh parallax, 35mm film grain, dust motes, Topic Stamp Pill, and character-weighted kinetic captions (`LTR` and `RTL` via HarfBuzz/Raqm).
- **4-Beat Locked-Sync Audio Mastering (`engine/audio_master.py`):**
  - Per-beat silence trimming, `atempo=1.03–1.08`, VO Presence Boost (`acompressor` + `1.55x` + `voice * 1.12`), exact `0.22s` inter-beat pauses, dynamic music ducking, synced whip-whooshes, sub-bass booms, electronic lock-on SFX, and two-pass `-14 LUFS` `loudnorm`.
- **Schedule & Engagement Exporter (`engine/exporter.py`):**
  - Generates `.srt` subtitles plus `schedule_pack.csv` and `schedule_pack.md` with publish windows, `Not made for kids` audience setting, `1/day` cadence, `#tags`, and binary pinned-comment prompts.
- **72-Hour Audit Triage (`engine/audit_rules.py`):**
  - Evaluates Studio exports against `Stayed to watch %`, `Average % viewed`, and `Views` after 72 hours to flag `UNLIST_AND_REDO`, `HOOK_SWAP`, `REPACKAGE`, or `CLONE_AND_EXPAND`.

## Requirements

- Python `3.10+`
- `ffmpeg` installed and on `PATH`
- `Pillow` compiled with `libraqm` (required for `RTL` Arabic/connected scripts)
- `numpy`

```bash
pip install -r requirements.txt
```

## Quickstart

1. Copy `channels/template_channel.json` (or use a preset like `channels/mind_shadows.json`, `channels/hidden_atlas.json`, or `channels/hidden_blueprint.json`).
2. Add your 9:16 scene images/videos, per-beat `.wav` files (`beat_wavs`), and background music track, then define your episodes in `episodes/my_batch.json` (see `episodes/sample_batch.json`).
3. Run the pipeline:

```bash
python run_batch.py --channel channels/hidden_blueprint.json --episodes episodes/sample_batch.json
```

4. Run the 72-hour audit triage on a Studio CSV export:

```bash
python -m engine.audit_rules --csv path/to/studio_export.csv
```

## Repository Structure

```text
yt-shorts-cinema-engine/
├── VERSION
├── CHANGELOG.md
├── run_batch.py
├── requirements.txt
├── .gitignore
├── README.md
├── channels/
│   ├── template_channel.json
│   ├── mind_shadows.json
│   ├── hidden_atlas.json
│   └── hidden_blueprint.json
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
