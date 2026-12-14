# SPEC — what one short is

One short = one episode JSON + 4 scene images + 4 beat wavs + a music offset. The engine turns
that into one mp4, one `.srt` and a schedule-pack row. The same mp4 is posted to YouTube Shorts,
TikTok and Instagram Reels, so the generation layer also writes one captions file per short with
the text each platform needs (section 5.1). Everything below is what the generator layer has to
produce, and what the engine will refuse if it does not.

`episodes/example_ep_01.json` is short 1, fully written, and passes the gate. Use it as the
shape reference for all 90.

## 1. The episode JSON

`run_batch.py` reads an array of these. Every field below is read by the engine; a missing one
raises or silently produces a broken render.

| field | type | rule |
|---|---|---|
| `id` | str | `gzb_001` … `gzb_090`, matches `plan/shorts.json` |
| `slug` | str | ascii, from `plan/shorts.json`, used in every filename |
| `title` | str | Egyptian Arabic working title. With `auto_hashtag_title` the engine rewrites it to `#lead_tag <title> #shorts` |
| `publish_time` | str | label only, e.g. `Day 01 · slot 1 · 18:00 EET`. Nothing reads it but the schedule pack |
| `cta_type` | str | `LoopQuestion` for all 90 |
| `cta_color` | hex | `#E2572D`, the brand orange. Colours the last beat's caption |
| `archetype` | str | one of the 9 keys in `engine/tn_blueprint.py`: `contrast_split`, `authority_trap`, `moment_of_shock`, `forensic_expose`, `mask_slip`, `x_ray_cutaway`, `design_flaw_fix`, `stress_test`, `map_border_shock` |
| `thumbnail_text` | str | 1-3 tokens, Arabic. Must share no word of 3+ characters with `title` |
| `subject_setup` | str | English, one sentence: what is physically in the first frame |
| `focal_tension` | str | English, one sentence: what the eye is pulled to |
| `stamp` | str | the topic pill, uppercase English, 2-4 words, e.g. `THE QUEUE` |
| `beats` | str[4] | the script, Egyptian Arabic. See section 2 |
| `beat_wavs` | str[4] | `assets/<id>/beat_1.wav` … `beat_4.wav`, 48kHz or any rate, mono or stereo |
| `scenes` | str[4] | `assets/<id>/scene_01.jpg` … `scene_04.jpg`, exactly 1440x2560, or 9:16 clips |
| `music_offset` | float | seconds into the licensed bed where this short starts |
| `callout` | object | optional: `{"scene_path", "box": [x0,y0,x1,y1], "label"}`, box in the 1440x2560 source space |
| `description` | str | Arabic, one or two lines, with hashtags |
| `tags` | str | comma separated, Arabic and English |
| `pinned_comment` | str | one binary question, Egyptian Arabic, with a hand emoji |
| `voice_wav` | str | do not use. Single-file fallback, caption timing is estimated and drifts |

## 2. The four beats

The engine assumes exactly four beats. It uses beat 1 for the opening, beat 2's start for the
flip flash (`flip_t`), and beat 4's start for the loop closer (`cta_t`): from that moment the
music dips and the caption takes `cta_color`.

- **Total 40-48 Arabic words.** That lands at 12-18 seconds after the 0.22s inter-beat pauses.
- **Beat 1: 5-8 words, 2.0-3.0 seconds of speech.** This is a hard requirement, not a style note.
  The gate needs the first whip-cut inside 2.0-3.0s, and a beat 1 under 2.0s produces no whip at
  all, so the batch aborts.
- **Beat 1 carries the sharpest clause of the hook** from `plan/shorts.json`, on screen and
  spoken. The rest of the hook continues into beat 2. Do not put the whole hook line in beat 1:
  it is 20+ words and would be a 7-second opener.
- **Beat 4 is the loop closer:** a short binary question that sends the viewer back to 0.0s. No
  "subscribe", no "follow", no spoken CTA.
- **One idea per short.** The hook names it in beat 1, beats 2 and 3 develop that one idea, beat 4
  turns it back on the viewer.
- **Egyptian dialect, spoken.** The course text is the source of the argument, not the wording.
  Never lift the course's written sentences into a caption.

## 3. Assets per short

Four scenes, four beats, one thumbnail. For 90 shorts that is 360 scene images, 360 wavs, 90
thumbnails.

- **Scene images: 1440x2560 (9:16), no exceptions.** The engine stretches anything else, and a
  stretched still is the second defect to fix. Keep the subject inside x=90..860, y=280..1350 of
  the 1080x1920 frame: the bottom 570px carries captions and the top 280px carries the watermark
  and stamp.
- **No baked-in text in a scene image.** Captions, stamp and watermark are drawn by the renderer.
- **Beat wavs:** one file per beat, speech only, no music, no silence padding needed (the engine
  trims). Same voice, same settings across all four, or the loudness jumps between beats.
- **Thumbnail:** 1080x1920 png, 1-3 Arabic words, the same palette. The engine does not make it;
  the pack expects `<id>_<slug>_tn.png`.
- **Music:** one licensed bed for the channel, referenced by `channel.gazibeya.json`. Nothing in
  the repo supplies one. Pick a different `music_offset` per short so consecutive posts do not
  open on the same bar.

## 4. The pre-render gate

`engine/tn_blueprint.py`, called from `run_batch.py` before every render. Six rules, and two of
them do not actually check anything today.

| rule | value | enforced |
|---|---|---|
| thumbnail tokens | 1-3 whitespace tokens | yes, raises |
| thumbnail vs title overlap | no shared word of 3+ chars, punctuation stripped, `#tag` words ignored | yes, raises |
| archetype | must be one of the 9 keys | yes, raises |
| focal point in safe zone | x 90-860, y 280-1350 | **no.** `run_batch` passes no `focal_xy`, so it always validates the default (475,780). Compose to the rule yourself |
| beat 1 delivers the payoff | boolean | **no.** Passed as a constant `True` |
| first whip-cut | inside 2.0-3.0s | yes, raises. Satisfied by a 2.0-3.0s beat 1 |
| pattern-interrupt gap | max 3.0s | yes, raises. Satisfied automatically by the 1.85s sub-shot rule |

`tools/preflight.py` in this folder runs the two real text rules plus the beat budget over every
episode JSON before you spend a cent on TTS or images. Run it first, always.

## 5. Output layout

Per short, from `run_batch.py`:

```text
output/
├── gzb_001_the_queue.mp4          1080x1920, 30fps, h264 crf24 + AAC 192k, -14 LUFS
├── gzb_001_the_queue.srt          clause-level captions
├── gzb_001_the_queue_tn.png       thumbnail — the new layer produces this
├── gzb_001_the_queue.captions.json  YouTube, TikTok and Instagram text — the new layer
│                                  produces this, the engine does not (section 5.1)
├── schedule_pack.csv              one row per episode
├── schedule_pack.md               same, readable
└── manifest.jsonl                 one line per attempt — the new layer writes this
intermediate/
└── gzb_001_*.wav / *_video_only.mp4    throwaway, gitignored
assets/
└── gzb_001/scene_01..04.jpg, beat_1..4.wav, tn.png
episodes/
├── gzb_001.json … gzb_090.json    one file per episode
└── batch_all.json                  all 90 in order, the file run_batch reads
```

`write_schedule_pack` runs once at the end of `run()` over the list it was handed. If the queue
calls the pipeline one episode at a time, the pack is overwritten with a single row each time.
Either render the whole batch in one call at the end, or rebuild the pack from the manifest.

### 5.1 The captions file

`output/<id>_<slug>.captions.json`, one per short, written by the generation layer next to the mp4.
It is the only place the platform text lives: the schedule pack stays a YouTube artifact, and
TikTok and Instagram read from here. Nothing reads it back; it is the text a human pastes when
posting. Shape:

```json
{
  "id": "gzb_001",
  "slug": "screen_1_the_entry_gate",
  "video": "gzb_001_the_queue.mp4",
  "youtube": {
    "title": "#جاذبية ليه بتتوتر لما بنت حلوة تدخل المكان؟ #shorts",
    "description": "the episode description, with its hashtags",
    "tags": "جاذبية, ثقة بالنفس, تطوير الذات, علم نفس",
    "pinned_comment": "انت واقف في الطابور، ولا ماشي جنبها؟ 👇"
  },
  "tiktok": {
    "caption": "first line is the hook, then the tags",
    "hashtags": ["#جاذبية", "#علم_نفس", "#تطوير_الذات"],
    "char_count": 141
  },
  "instagram": {
    "caption": "first line is the hook, then the tags",
    "hashtags": ["#جاذبية", "#علم_نفس", "#تطوير_الذات"],
    "char_count": 148
  }
}
```

Rules:

- `youtube.title` is the string the engine actually writes, after `format_v12_title`, not the raw
  working title. It has to fit 100 characters with the lead tag and `#shorts` included.
- `youtube.description` is the episode `description` with its hashtags, first line carrying the
  hook. YouTube allows 5,000 characters and ignores every hashtag on a video that has more than 60.
- `tiktok.caption` and `instagram.caption` never contain `#shorts`.
- `instagram.hashtags` holds at most 5 entries. `tiktok.hashtags` holds 3 to 5.
- `char_count` is the length of that caption, so a limit breach is visible without recounting.
- One file per short, slug matching the mp4. PLATFORMS.md has the per-platform conventions.

## 6. Queue, retry, manifest

The engine has no batch robustness: a raise anywhere kills the run. The layer adds this.

- **Manifest** `output/manifest.jsonl`, one JSON object per attempt, append-only:
  `{"id","n","status","stage","attempt","started_at","finished_at","mp4","srt","tn","duration_s","script_sha","error"}`
  `status` is one of `scripted`, `voiced`, `imaged`, `rendered`, `done`, `failed`.
  `stage` names what it was doing when it failed: `script`, `tts`, `image`, `gate`, `render`,
  `probe`.
- **Skip rule:** an episode is done when the manifest's last line for it is `done`, the mp4, srt
  and tn all exist, and `script_sha` matches the current episode JSON. Anything else gets redone.
  `--force` overrides.
- **Retry:** up to 3 attempts per stage with backoff (2s, 8s, 30s) on network and provider
  errors. A gate failure is not retried: it means the script is wrong, so it goes back to the
  script step and is counted separately in the run report.
- **Isolation:** each episode runs in its own subprocess (`run_batch.py --episodes <one-episode
  file>`), so one crash cannot take the other 89 down. Render order changes the grain seed
  (`seed = idx*100`); that is cosmetic.
- **Report at the end:** `output/RUN_REPORT.md` — done, failed, retried, total wall time, total
  TTS characters, total images, and the list of episodes that never passed the gate.

## 7. Definition of done for one short

1. `preflight` passes on its episode JSON.
2. mp4 exists, `ffprobe` reports 1080x1920, 30fps, duration 8.0-19.0s.
3. Integrated loudness measured at -14 LUFS ±1, true peak at or under -1.5 dB.
4. `.srt` exists and is not empty; every caption clause is Arabic and fits the frame.
5. `_tn.png` exists at 1080x1920.
6. Manifest line written with `status: done`.
7. Frame 1 checked by eye: the hook is on screen, the subject is inside the safe zone, nothing is
   stretched.
8. The captions file exists, has all three platform blocks, and every caption sits inside its
   platform's limits (section 5.1).
