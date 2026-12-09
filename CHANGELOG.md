# Changelog

## V1.2 — Zero Spoken CTA, Automated Hashtag-First Titles & Animated Host Support
- **Automated Hashtag-First Title Formula (`format_v12_title`):** Deterministically prefixes each title with a niche-matched leading hashtag (`#lead_tag [Hook] #shorts`) using channel `lead_hashtag_rules`, while stripping `#`-prefixed tags from `assert_valid_click_hook` overlap checks.
- **Animated `.mp4`/`.mov` Host & Avatar Clips (`render_cinema_video`):** Decodes and caches 30fps `1440x2560` video clips alongside static 9:16 renders (supporting `Host_01`–`Host_07` rotation including `Host_06_MindShadows_GlassesCloseUp.mp4` and `Host_07_MindShadows_MirrorScarfTurn.mp4`).
- **Zero Spoken CTA / Sharp Question Loop Closer:** Eliminated 3–5s spoken *"Subscribe/Like"* closers; final beat uses `loop` color grading + `#FF1E42` loop question captions for `100%+` replay retention (with 1-line binary Pinned Comment driving engagement).
- **Emotion-Matched Frame 1 (`0.0s`):** Enforced both prop/object alignment AND facial emotion/mood alignment on Frame 1.
- **Plain-English Clarity & Breathing Room:** `40–48` words in everyday language, `atempo=1.03–1.08` pace, `0.22s` inter-beat pauses, and sub-18s tight runtime for explainer/atlas channels.
- **Voiceover Presence Boost:** `acompressor=threshold=-18dB:ratio=3:attack=5:release=60,volume=1.55` + `voice * 1.12` (music bed unchanged, `-14 LUFS`).
- **4-Beat Locked-Sync TTS & Clause-Snapped Captions:** Generate each beat as a separate TTS clip, trim/boost per beat, join with exact `0.22s` pauses (`build_locked_beat_voiceover`), snap intra-beat clauses to real silence valleys, and weight word highlights by character length.
- **Universal 35–65+ Adult Positioning:** Frame psychology episodes around universal adult respect, dignity, and boundary dynamics (long-term partnerships, family guilt-tripping, longtime friendships, workplace disrespect).
- **Channel Presets & Exporter Metadata:** Added `channels/mind_shadows.json`, `channels/hidden_atlas.json`, and `channels/hidden_blueprint.json`; `schedule_pack.csv/.md` now exports `Audience` (`Not made for kids`) and `Cadence` (`1/day`).

## V1.1 — Locked Production Standard (Wisconsin Cinema Cut)
- **Pre-Render Gate (`The TN Blueprint`):** `1–3` word bespoke `image_gen` thumbnail (`forensic_expose` / `contrast_split` / `authority_trap` / `moment_of_shock`), zero title-word overlap, mobile safe-zone (`x=90..860, y=280..1350`), Frame-1 (`0.0s`) visual anomaly + consequence hook (no textbook preambles).
- **Trailer-Grade Pacing:** First whip-whoosh + cut strictly inside `2.0s–3.0s`, followed by `1.2s–2.1s` rapid cuts (`<= 3.0s` max pattern-interrupt gap).
- **Camera & 2.5D Motion:** Cubic ease-out snap-zooms (`1 - (1 - u)^2.6`), `240px` 4-frame whip-pan motion blur, tinted flash-cut impacts on major story turns, handheld micro-shake (`sin(t*7.3)*4.5`) + breathing scale (`0.005*sin(t*2.8)`), `12` foreground bokeh orbs, `36` dust motes, `35mm` film grain, and `0.85s` source-locked crimson forensic callout box.
- **Audio Mastering:** Tightened `Orus` narration (`atempo=1.06–1.14`), ducked music bed, synced `0.16s` whip-whooshes, `75->28 Hz` sub-bass booms on story turns, `0.85s` electronic lock-on SFX, and two-pass `-14 LUFS` `loudnorm`.
- **Packaging:** `.mp4`, bespoke `image_gen` `_tn.png`, `.srt`, `#tags`, and 1-line binary pinned comment.
