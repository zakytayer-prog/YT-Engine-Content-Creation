# Handoff: Gazibeya Academy — 90 Arabic shorts

This folder is everything needed to build the missing generation layer on top of
`github.com/zakytayer-prog/YT-Engine-Content-Creation` and render 90 shorts for YouTube Shorts,
TikTok and Instagram Reels. The engine is already in the repo; this folder adds the course, the
plan, the look, the spec and the prompt.

## Read in this order

1. `SPEC.md` — what one short is, exactly. Field by field, asset by asset, gate rule by gate rule.
2. `STYLE.md` — the look. Six house rules taken from the teaser, and the four places the shorts
   deliberately depart from it.
3. `plan/shorts.json` (and `plan/shorts.csv`) — the 90 shorts: course day, source moment, format,
   the Egyptian Arabic hook, and the strongest-30 flag.
4. `PLATFORMS.md` — the three platforms: text limits, hashtag conventions, what differs between
   YouTube Shorts, TikTok and Instagram Reels.
5. `PROMPT.md` — the single prompt to paste into Claude Code.

## What the engine already does

Verified by running it, not by reading the README: V1.2, 5 commits, last commit `d104956`,
~930 lines of Python.

- Turns one episode JSON + a channel config into one 1080x1920 30fps mp4 (h264 + AAC 192k),
  measured at about -14 LUFS integrated, true peak -1.5 dB.
- Per-beat locked-sync voiceover: each beat's wav is trimmed and boosted separately, joined with
  exact 0.22s pauses, so caption timing comes from real audio instead of estimated word counts.
- Clause-level captions with word-by-word highlight, brand watermark, topic stamp pill, film grain,
  dust, bokeh, snap-zoom and whip-pan cuts, optional crimson callout box, LTR and RTL.
- A `.srt`, plus `schedule_pack.csv` and `schedule_pack.md` with slot, audience setting, title,
  description, tags and a pinned comment per episode.
- The TN Blueprint pre-render gate (`engine/tn_blueprint.py`): 1-3 word thumbnail, zero word
  overlap with the title, focal point inside the mobile safe zone, first whip-cut inside 2.0-3.0s,
  no pattern-interrupt gap over 3.0s.
- A 72-hour audit triage (`engine/audit_rules.py`) that sorts a Studio CSV export into
  UNLIST_AND_REDO / KEEP_LIVE_HOOK_SWAP / REPACKAGE_TAGS_AND_PIN / CLONE_AND_EXPAND / MONITOR.
- `public/` is a static control panel (blueprint check, audit, episode-JSON builder). Vercel only
  serves that page; nothing renders in the cloud.

## What it does not do

This is the work. None of it exists in the repo today.

- **Scripts.** The four beats per short are hand-written JSON. 90 shorts means 90 scripts.
- **Voice.** No TTS. The good path needs 4 separate wav clips per short. There is a single-file
  fallback (`voice_wav`), but then caption timing is estimated from word counts and drifts.
- **Visuals.** No image or video generation. 4 scene assets per short, 360 for the batch. The
  engine only prints image prompts as text.
- **Thumbnail.** `schedule_pack.csv` lists `<name>_tn.png`; nothing creates that file.
- **Music.** You supply a licensed bed and set the per-episode offset by hand. Nothing in the
  repo provides one.
- **Per-platform captions.** The engine writes one YouTube title and description per short. The
  TikTok and Instagram captions are new work, and so is the file that collects all three
  platforms' text for a short: one `output/<id>_<slug>.captions.json` per short (SPEC.md §5.1,
  PLATFORMS.md).
- **Publishing.** Nothing. The schedule pack is meant to be pasted into Studio by hand, and the
  TikTok and Instagram captions pasted from the captions file. In this handoff that is on purpose:
  files are handed back, not uploaded.
- **Batch robustness.** One bad episode kills the run. A beat-1 clip under 2s makes the gate
  raise and abort the batch after the `.srt` was already written. No retry, no resume, no record
  of what finished.
- **Engineering hygiene.** No tests, no CI, no license. Sample assets are not in the repo, so
  `episodes/sample_batch.json` does not run as-is.

## Two defects to fix before batch 1

Both are in `engine/cinema_renderer.py`.

1. **Arabic captions do not wrap.** The `direction == "rtl"` branch (around line 226) draws one
   line at (490, 1055) and never wraps. The `ltr` branch splits at three words into two lines.
   A six-word Arabic clause runs off both edges of the frame. Fix: measure with
   `draw.textlength(..., direction="rtl")` and wrap to about 900 px, two lines max, keeping the
   per-clause highlight.
2. **Any still that is not exactly 9:16 is stretched.** Line 91 resizes scene stills to
   1440x2560 with no crop, so a 1024x1024 or 1536x1024 image is distorted. Video clips are
   cropped correctly in `get_anim_frames` (scale to cover, then centre crop). Fix: do the same
   cover-crop for stills.

## Environment

- Python 3.10+, `ffmpeg` on PATH, `numpy`, and `Pillow` built with `libraqm` (required for Arabic
  shaping). `requirements.txt` only lists numpy and pillow; ffmpeg is external.
- Arabic-capable fonts. The channel configs ship hardcoded Linux Liberation paths, which have no
  Arabic glyphs: the watermark renders as empty boxes. Point `font_bold` and `font_regular` at an
  Arabic face (Noto Kufi Arabic, IBM Plex Sans Arabic, Cairo) and keep the heavy weight for
  captions.
- TTS and image generation keys are not in the repo. `PROMPT.md` tells Claude to ask for them
  rather than substitute stock footage or placeholder art.

## Folder map

```text
handoff/
├── README.md              this file
├── SPEC.md                what one episode is: JSON shape, beats, assets, gate, output
├── STYLE.md               six house rules + four departures from the teaser
├── PLATFORMS.md           YouTube Shorts, TikTok and Instagram Reels: limits, hashtags, what differs
├── PROMPT.md              the one prompt to paste into Claude Code
├── .gitignore             re-includes the mp4/png under handoff/ that the repo ignores
├── channel.gazibeya.json  engine channel config starter: rtl, Arabic hashtag rules, TODOs
├── course/
│   ├── day-01.txt … day-09.txt   the course text, one file per day
│   ├── day-10.txt         empty on purpose: the day opens, no text exists
│   └── 00-header.txt      cover page
├── plan/
│   ├── shorts.json        the 90, machine-readable, with ids and slugs
│   └── shorts.csv         the same, for a spreadsheet
├── style/
│   ├── gazibeya-cafe-ad-1080x1920.mp4   his teaser, the style reference (15.7 MB)
│   └── frames/            seven stills pulled from it, one per beat of the teaser
├── tools/
│   └── preflight.py       checks episode JSONs against the gate before any spend
└── episodes/
    └── example_ep_01.json short 1, fully written and passing the gate
```

## Facts worth knowing

- Compute is not the bottleneck. A test run of this engine measured about 0.3s per rendered frame:
  ~90s for a 9s short, ~3 min for an 18s one, so all 90 is roughly 3-4 hours of machine time.
- The repo's `.gitignore` ignores `*.mp4`, `*.wav`, `*.png`, `*.jpg` and `assets/`.
  `handoff/.gitignore` re-includes the style assets so the teaser and frames commit with the
  folder. Generated media stays ignored.
- The course advertises ten days and the teaser's end card says `10-DAY COURSE`, but the source text
  covers nine days and day 10 is an empty unlock line. `course/day-10.txt` is that empty file. Do
  not invent day 10, and do not put "10-day" on screen in the shorts.
- Short 1 opens on a "95%" line, and so does the teaser's voiceover. If the teaser is still
  running as an ad when the series starts, the first post reads as a repeat: either start the
  series at short 4 or rewrite short 1's opening clause.
- `course/` is a PDF text extraction. Arabic in it has artifacts (doubled alef, reversed order in
  places). It is good enough to source moments and arguments. The hooks in `plan/shorts.json` are
  clean text and are canonical.
