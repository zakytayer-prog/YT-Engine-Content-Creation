# The prompt

Paste everything below this line into Claude Code, opened at the repo root
(`github.com/zakytayer-prog/YT-Engine-Content-Creation`).

---

You are working in the YT-Engine-Content-Creation repo (Python, V1.2): a 9:16 short renderer
that assembles, captions, masters and packages a short from one episode JSON. Every short goes to
three platforms, YouTube Shorts, TikTok and Instagram Reels, from the same mp4, so each one ships
with captions written for all three. A `handoff/` folder has been added at the repo root. Read
these before writing any code, in this order:

1. `handoff/README.md` — what the engine does, and more importantly what it does not.
2. `handoff/SPEC.md` — what one episode is: the JSON, the four beats, the assets, the gate, the
   output layout, the queue contract.
3. `handoff/STYLE.md` — the look: six house rules, and the four places the shorts deliberately
   depart from the reference teaser.
4. `handoff/PLATFORMS.md` — the three platforms: the text each one needs, its limits and its
   hashtag conventions.
5. `handoff/plan/shorts.json` — the 90 shorts. `handoff/episodes/example_ep_01.json` is one
   finished episode; treat it as the shape reference.
6. `handoff/channel.gazibeya.json` — the channel config, with its TODOs.

Your job: build the generation layer the engine is missing, then produce and render all 90 shorts,
with the per-platform captions for each one.

## Switches, fixed

- Language: Arabic, Egyptian dialect. Captions and voiceover both.
- Voice: text-to-speech, one voice for all 90.
- Visuals: AI-generated stills, four per short, 9:16.
- Platforms: YouTube Shorts, TikTok and Instagram Reels. One 9:16 mp4 serves all three: no
  re-render, no re-cut, no second export. What differs per platform is the text around it.
- Output: files handed back in a folder. Do not upload to YouTube, TikTok or Instagram, do not
  call the YouTube Data API or any TikTok or Instagram API, do not schedule anything. The
  captions are handed back as files and a human posts them.

## Step 0 — fix two defects first

Both are in `engine/cinema_renderer.py`, both described in `handoff/README.md`:

1. Arabic captions do not wrap: the RTL branch draws one line and it runs off both edges.
2. Any still that is not exactly 1440x2560 is stretched to fit, so a square or landscape image
   comes out distorted.

Fix both, render one test frame each way, and show me the before and after before you touch the
batch.

## Step 1 — the scripts

Write `episodes/gzb_001.json` … `gzb_090.json` from `handoff/plan/shorts.json` and
`handoff/course/day-*.txt`. You can write them yourself in batches or call a model through an API;
either way each one is a JSON object in the shape of `handoff/episodes/example_ep_01.json`.

Non-negotiable, from SPEC.md §2:

- Exactly 4 beats, 40-48 Arabic words in total.
- Beat 1 is 5-8 words and 2.0-3.0 seconds of speech, and it carries the sharpest clause of that
  short's hook. The rest of the hook goes into beat 2. A beat 1 shorter than 2 seconds aborts the
  batch at the gate.
- Beat 4 is a binary loop question that sends the viewer back to the start. No spoken CTA.
- One idea per short, sourced from that short's `source_moment` and course day. No sentence, image
  prompt or shot list is reused across shorts.
- `thumbnail_text` is 1-3 Arabic words and shares no word of 3+ characters with the title.
- Fill `stamp`, `archetype` (one of the nine in `engine/tn_blueprint.py`), `subject_setup`,
  `focal_tension`, `description`, `tags`, `pinned_comment`, `publish_time`.

Run `python handoff/tools/preflight.py handoff/episodes --channel handoff/channel.gazibeya.json`
until all 90 pass. Do not change the gate thresholds to make a script pass: the script changes,
not the gate.

## Step 1b — the per-platform captions

One file per short, `output/<id>_<slug>.captions.json`, holding the text each platform needs. The
shape and the field rules are in SPEC.md §5.1; the conventions are in PLATFORMS.md.

- YouTube: the title the engine actually writes (`#lead_tag <title> #shorts`, 100 characters max)
  and the description with its hashtags.
- TikTok: one caption and no title field. The first line is the hook, three to five hashtags at
  the end, no `#shorts`.
- Instagram Reels: one caption and no title field. The first line is the hook, at most five
  hashtags, no `#shorts`.
- Write the TikTok and Instagram captions as speech, not as the YouTube description pasted twice.
  Same idea, its own wording.
- Arabic hashtags first, hashtags on their own line at the end.

## Step 2 — voice

`tools/tts.py`: one TTS call per beat, Egyptian Arabic, writing `assets/<id>/beat_1.wav` …
`beat_4.wav`. Use the per-beat clips, never the single-file `voice_wav` fallback: caption sync
depends on real audio per beat. Same voice and settings across all four beats and all 90 shorts.
Key from the environment (`ELEVENLABS_API_KEY`, or whichever provider you have a key for). If
there is no key, stop and ask me.

## Step 3 — images

`tools/images.py`: four stills per short at exactly 1440x2560, plus the 1080x1920 `<id>_<slug>_tn.png`
the schedule pack expects and the engine never makes. Prompt each scene from `subject_setup`,
`focal_tension`, the beat text and STYLE.md (palette `#080C11` / `#ECE5DA` / `#E2572D`, the motif
for the invisible, no room-turns device). No text inside the image: captions, stamp and watermark
are drawn by the renderer. Keep the subject inside x=90..860, y=280..1350 of the 1080x1920 frame.
If there is no image key, stop and ask me. Do not substitute stock photos or flat placeholders.

## Step 4 — the queue

`tools/queue.py`, per SPEC.md §6:

- Preflight every script first, then per episode: tts, images, render, probe, manifest.
- One subprocess per episode (`run_batch.py --channel handoff/channel.gazibeya.json --episodes
  <one-episode file>`), so one crash cannot take the other 89 down.
- Up to 3 attempts per stage with backoff on network and provider errors. A gate failure is not
  retried: it goes back to the script step.
- `output/manifest.jsonl`, one line per attempt, and `output/RUN_REPORT.md` at the end.
- Rebuild `schedule_pack.csv` from the manifest after the batch, not per episode: `run_batch.py`
  rewrites the pack each run and would otherwise leave one row.
- Resume: skip an episode whose last manifest line is `done` with a matching `script_sha`.

## Step 5 — run it

Prove it on `gzb_001` first. Render it, measure loudness with ffmpeg, check frame 1 by eye, and
send me the mp4, the `.srt`, the captions file and two stills. After I say go, run all 90.

## Environment and what to ask for

- Python 3.10+, ffmpeg on PATH, numpy, Pillow built with libraqm (Arabic shaping).
- An Arabic font in `assets/fonts/`, pointed at by `channel.gazibeya.json`. The Liberation paths in
  the other channel configs have no Arabic glyphs and render the watermark as empty boxes.
- A licensed music bed at the path in `channel.gazibeya.json`. Nothing in the repo has one. If you
  do not have it, ask me; do not ship a placeholder bed.
- Ask, do not guess, for: the TTS key, the image key, the font, the music bed, and the YouTube
  channel details (not needed yet, since nothing is uploaded).

## One risk, once

YouTube renamed its "repetitious content" policy to "inauthentic content" in July 2025, and it
covers mass-produced, templated uploads. Ninety shorts from one template is exactly the shape it
targets. That is why every short has to carry its own argument from its own moment of the course.
If two scripts come out interchangeable, rewrite one of them.

TikTok and Instagram police the same thing under their own rules. TikTok's Community Guidelines
put unoriginal content and re-uploads under "Unoriginal Content and Intellectual Property Rights",
and Instagram's Recommendations Guidelines downrank unoriginal and repetitive posts. So the same
short does not go out with the same words three times: each platform's caption is written on its
own, from the same idea. PLATFORMS.md has the detail.

## Done

SPEC.md §7, for all 90. Report what got built, what failed and why, total TTS characters, total
image calls, wall time, and the output folder path. Nothing is published anywhere.
