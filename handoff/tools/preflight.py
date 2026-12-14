#!/usr/bin/env python3
"""Check episode JSON files against the TN Blueprint before spending money on TTS or images.

Usage (from the repo root, so `engine` imports):
    python handoff/tools/preflight.py handoff/episodes/*.json
    python handoff/tools/preflight.py handoff/episodes --channel handoff/channel.gazibeya.json

Checks the two text rules the gate really enforces, the beat budget the gate depends on, and the
field completeness run_batch.py needs. Exits 1 if any episode fails.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.getcwd())

from engine.tn_blueprint import (  # noqa: E402
    TN_BLUEPRINT,
    assert_valid_click_hook,
    format_v12_title,
)

REQUIRED = [
    "id", "slug", "title", "publish_time", "cta_type", "cta_color", "archetype",
    "thumbnail_text", "subject_setup", "focal_tension", "stamp", "beats",
    "beat_wavs", "scenes", "music_offset", "description", "tags", "pinned_comment",
]
TOTAL_WORDS = (38, 50)     # SPEC.md: 40-48, with slack
BEAT1_WORDS = (5, 9)       # SPEC.md: 5-8, with slack
ARABIC = set("ابتثجحخدذرزسشصضطظعغفقكلمنهويىةءأإآؤئ٪")


def words(s: str) -> list[str]:
    return [w for w in s.split() if w]


def arabic_ratio(s: str) -> float:
    letters = [c for c in s if c.isalpha() or c in ARABIC]
    if not letters:
        return 0.0
    return sum(1 for c in letters if c in ARABIC) / len(letters)


def check(ep: dict, channel: dict | None) -> list[str]:
    errs: list[str] = []

    for field in REQUIRED:
        if field not in ep:
            errs.append(f"missing field {field}")
    if errs:
        return errs

    beats, scenes, wavs = ep["beats"], ep["scenes"], ep["beat_wavs"]
    if len(beats) != 4:
        errs.append(f"beats must be 4, got {len(beats)}")
    if len(scenes) != 4:
        errs.append(f"scenes must be 4, got {len(scenes)}")
    if len(wavs) != 4:
        errs.append(f"beat_wavs must be 4, got {len(wavs)}")

    if beats:
        counts = [len(words(b)) for b in beats]
        total = sum(counts)
        if not TOTAL_WORDS[0] <= total <= TOTAL_WORDS[1]:
            errs.append(f"total words {total} outside {TOTAL_WORDS[0]}-{TOTAL_WORDS[1]} (per beat {counts})")
        if not BEAT1_WORDS[0] <= counts[0] <= BEAT1_WORDS[1]:
            errs.append(f"beat 1 has {counts[0]} words, needs {BEAT1_WORDS[0]}-{BEAT1_WORDS[1]} so the first cut lands inside 2.0-3.0s")
        for i, b in enumerate(beats, 1):
            if arabic_ratio(b) < 0.7:
                errs.append(f"beat {i} is not mostly Arabic")
            if "\n" in b:
                errs.append(f"beat {i} contains a newline")

    if ep.get("archetype") not in TN_BLUEPRINT["archetypes"]:
        errs.append(f"unknown archetype {ep.get('archetype')!r}")

    title = ep["title"]
    if channel and channel.get("auto_hashtag_title", True):
        title = format_v12_title(
            title,
            " ".join(beats),
            rules=channel.get("lead_hashtag_rules"),
            default_tag=channel.get("default_lead_hashtag", "#facts"),
        )
    try:
        assert_valid_click_hook(title=title, thumbnail_text=ep["thumbnail_text"], archetype=ep["archetype"])
    except ValueError as exc:
        errs.append(f"gate: {exc}")

    for p in list(scenes) + list(wavs):
        if not isinstance(p, str) or "/" not in p:
            errs.append(f"bad asset path {p!r}")

    co = ep.get("callout")
    if co:
        box = co.get("box") or []
        if len(box) != 4 or not all(isinstance(v, int) for v in box):
            errs.append("callout.box must be 4 integers in 1440x2560 source space")
        elif not (0 <= box[0] < box[2] <= 1440 and 0 <= box[1] < box[3] <= 2560):
            errs.append("callout.box outside the 1440x2560 source frame")
        if co.get("scene_path") not in scenes:
            errs.append("callout.scene_path must be one of scenes")

    if not ep["thumbnail_text"].strip():
        errs.append("thumbnail_text is empty")
    if len(ep["thumbnail_text"].split()) > 3:
        errs.append("thumbnail_text has more than 3 tokens")

    return errs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+", help="episode JSON files, or directories of them")
    ap.add_argument("--channel", default=None, help="channel config JSON, for the hashtag title rules")
    args = ap.parse_args()

    channel = json.load(open(args.channel, encoding="utf-8")) if args.channel else None

    files: list[str] = []
    for p in args.paths:
        if os.path.isdir(p):
            files += sorted(os.path.join(p, f) for f in os.listdir(p) if f.endswith(".json"))
        else:
            files.append(p)

    failed = 0
    checked = 0
    for path in files:
        data = json.load(open(path, encoding="utf-8"))
        episodes = data if isinstance(data, list) else [data]
        for ep in episodes:
            checked += 1
            errs = check(ep, channel)
            tag = ep.get("id", os.path.basename(path))
            if errs:
                failed += 1
                print(f"FAIL {tag}")
                for e in errs:
                    print(f"     - {e}")
            else:
                print(f"PASS {tag}")

    print(f"\n{checked - failed}/{checked} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
