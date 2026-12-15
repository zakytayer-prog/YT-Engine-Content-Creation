#!/usr/bin/env python3
"""Build episodes/gzb_001..090.json and episodes/batch_all.json from tools/scripts_src/*.py.

The scripts (beats, titles, image direction) are hand-written in tools/scripts_src/. This file
only assembles the fixed fields (ids, slugs, asset paths, schedule label, music offset,
description, tags) and runs local checks the preflight gate does not:
  - beat 1 is 5-8 words, total 40-48 (the SPEC numbers, tighter than preflight's slack)
  - thumbnail/title share no word of 3+ chars (same rule as the gate)
  - no two shorts share a near-identical beat, title, stamp, thumbnail or subject_setup
  - no "10" day count on screen

Usage: python tools/build_episodes.py [--check-only]
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import sys
from itertools import combinations

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "tools", "scripts_src")
PLAN = os.path.join(ROOT, "handoff", "plan", "shorts.json")
OUT = os.path.join(ROOT, "episodes")

SLOTS = ["13:00", "18:00", "21:30"]  # Cairo time, 3 per day
MUSIC_BED_S = 60.0
SHORT_MAX_S = 19.1  # owner decision 2026-12-14; mirrors max_duration_s in the channel config

DAY_TAGS = {
    1: "وعي ذاتي, ردود الفعل",
    2: "تقدير الذات, برامج نفسية",
    3: "الطفولة, الرجولة",
    4: "الاكتمال الداخلي, لغة الجسد",
    5: "الثبات, الهدوء",
    6: "طلب الرضا, الثقة",
    7: "الاستجابة, الصمت",
    8: "الندرة والوفرة, الخوف من الخسارة",
    9: "أول ٣٠ ثانية, القيادة",
}
BASE_TAGS = "جاذبية, أكاديمية جاذبية, ثقة بالنفس, تطوير الذات, علم نفس, رجالة, Gazibeya Academy, self development, psychology, shorts"
PUNCT = re.compile(r"[\.,،؛:!؟?\"'«»…\-—()]")


def load_src() -> list[dict]:
    shorts: list[dict] = []
    for f in sorted(os.listdir(SRC)):
        if not f.endswith(".py"):
            continue
        spec = importlib.util.spec_from_file_location(f[:-3], os.path.join(SRC, f))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        shorts += mod.SHORTS
    return sorted(shorts, key=lambda s: s["n"])


def toks(s: str) -> list[str]:
    return [w for w in PUNCT.sub(" ", s).split() if w]


def norm(w: str) -> str:
    w = re.sub("[أإآ]", "ا", w)
    return w.replace("ى", "ي").replace("ة", "ه")


def description(src: dict, hook: str) -> str:
    first = src.get("desc") or hook
    return f"{first} #جاذبية #تطوير_الذات #shorts"


def build(src: dict, plan: dict) -> dict:
    n = src["n"]
    pid = f"gzb_{n:03d}"
    assert plan["id"] == pid, (plan["id"], pid)
    day = (n - 1) // 3 + 1
    slot = (n - 1) % 3
    return {
        "id": pid,
        "slug": plan["slug"],
        "title": src["title"],
        "publish_time": f"Day {day:02d} · slot {slot + 1} · {SLOTS[slot]} EET",
        "cta_type": "LoopQuestion",
        "cta_color": "#E2572D",
        "archetype": src["arch"],
        "thumbnail_text": src["tn"],
        "subject_setup": src["setup"],
        "focal_tension": src["tension"],
        "stamp": src["stamp"],
        "labels": src["labels"],
        "beats": src["beats"],
        "beats_say": src.get("say") or src["beats"],
        "beat_speed": src.get("speed") or [1.0] * 4,
        "beat_wavs": [f"assets/{pid}/beat_{i}.wav" for i in range(1, 5)],
        "scenes": [f"assets/{pid}/scene_{i:02d}.jpg" for i in range(1, 5)],
        "music_offset": round(((n - 1) * 13.7) % (MUSIC_BED_S - SHORT_MAX_S), 1),
        "description": description(src, plan["hook_ar"]),
        "tags": f"{BASE_TAGS}, {DAY_TAGS[plan['course_day']]}",
        "pinned_comment": src["pin"],
        "course_day": plan["course_day"],
        "source_moment": plan["source_moment"],
    }


def local_checks(eps: list[dict]) -> list[str]:
    errs: list[str] = []
    for ep in eps:
        i = ep["id"]
        c = [len(b.split()) for b in ep["beats"]]
        if not 5 <= c[0] <= 8:
            errs.append(f"{i}: beat 1 has {c[0]} words (5-8)")
        if not 40 <= sum(c) <= 48:
            errs.append(f"{i}: total {sum(c)} words (40-48) {c}")
        tt = {norm(w) for w in toks(ep["title"]) if len(w) >= 3}
        nn = {norm(w) for w in toks(ep["thumbnail_text"]) if len(w) >= 3}
        if tt & nn:
            errs.append(f"{i}: thumbnail shares {tt & nn} with title")
        if not 1 <= len(ep["thumbnail_text"].split()) <= 3:
            errs.append(f"{i}: thumbnail_text must be 1-3 words")
        if not ep["beats"][3].rstrip().endswith("؟"):
            errs.append(f"{i}: beat 4 must end on a question")
        if re.search(r"(١٠|10)\s*(أيام|ايام|يوم|DAY)", " ".join(ep["beats"]) + ep["title"]):
            errs.append(f"{i}: mentions the 10-day count")
        # no invented statistics ("95% of men..."): a percentage of people is a factual claim the course does not source
        pub = " ".join(ep["beats"]) + " " + ep["title"] + " " + ep["description"] + " " + ep["thumbnail_text"]
        if re.search(r"[0-9٠-٩]+\s*[٪%]\s*(من|of)", pub):
            errs.append(f"{i}: unsourced percentage claim")
        if len(ep["labels"]) != 4 or any(l != l.upper() for l in ep["labels"]):
            errs.append(f"{i}: labels must be 4 uppercase English")
    for key in ("title", "stamp", "thumbnail_text", "subject_setup"):
        seen: dict[str, str] = {}
        for ep in eps:
            k = ep[key].strip()
            if k in seen:
                errs.append(f"{ep['id']}: {key} duplicates {seen[k]}")
            seen[k] = ep["id"]
    # near-duplicate beats 2-3 (the idea) by token Jaccard
    bags = {ep["id"]: set(norm(w) for w in toks(ep["beats"][1] + " " + ep["beats"][2]) if len(w) > 2) for ep in eps}
    for a, b in combinations(bags, 2):
        j = len(bags[a] & bags[b]) / max(1, len(bags[a] | bags[b]))
        if j > 0.30:
            errs.append(f"{a}/{b}: beats 2-3 too similar (jaccard {j:.2f})")
    return errs


def main() -> int:
    plan = {p["id"]: p for p in json.load(open(PLAN, encoding="utf-8"))["shorts"]}
    src = load_src()
    eps = [build(s, plan[f"gzb_{s['n']:03d}"]) for s in src]
    errs = local_checks(eps)
    for e in errs:
        print("CHECK", e)
    print(f"{len(eps)} episodes built, {len(errs)} local issues")
    if "--check-only" in sys.argv:
        return 1 if errs else 0
    os.makedirs(OUT, exist_ok=True)
    for ep in eps:
        with open(os.path.join(OUT, f"{ep['id']}.json"), "w", encoding="utf-8") as f:
            json.dump(ep, f, ensure_ascii=False, indent=2)
            f.write("\n")
    with open(os.path.join(OUT, "batch_all.json"), "w", encoding="utf-8") as f:
        json.dump(eps, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return 1 if errs else 0


def script_sha(ep: dict) -> str:
    return hashlib.sha256(json.dumps(ep, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]


if __name__ == "__main__":
    raise SystemExit(main())
