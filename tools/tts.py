#!/usr/bin/env python3
"""Per-beat voiceover through the ElevenLabs API: assets/<id>/beat_1..4.wav.

One call per beat, the same voice, model and settings for every beat of all 90 shorts (never the
single-file voice_wav fallback). A wav is regenerated only when its beat text changes: the text
hash is kept in beat_N.txt next to it. Every billed call appends to output/tts_usage.jsonl.

The key: ELEVENLABS_API_KEY if set; otherwise the request goes out with a placeholder and the
session's network proxy injects the real key for api.elevenlabs.io.

Usage:
    python tools/tts.py episodes/gzb_001.json [more.json ...] [--force]
Exit 1 if any beat failed or beat 1 is outside 2.0-3.0s of speech.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = 4242
# Voice profiles. LOCKED by the owner 2026-12-18: "hd" is the channel narrator from now on.
# Reference take: handoff/refs/voice_lock_short1_hd.mp3 (eleven_v3, seed 4242, ar, no voice_settings).
# "asmaa" stays for the old gzb_* episodes (so their cached takes do not change) and for the
# girl's lines inside scenes. An episode can pick a profile with "voice": "<name>".
VOICES = {
    "hd": {"voice_id": "aT4fxmtflmkxC1saGb5D", "model_id": "eleven_v3", "settings": None},  # Hd (owner clone)
    "asmaa": {"voice_id": "NwMzeQCEU9Ecy3zXYTkV", "model_id": "eleven_v4",                  # Asmaa - Natural & Engaging Egyptian
              "settings": {"stability": 0.5, "similarity_boost": 0.8, "style": 0.0, "use_speaker_boost": True, "speed": 1.0}},
}
DEFAULT_VOICE = "hd"
# Kept for callers that read the narrator's ids directly.
VOICE_ID = VOICES[DEFAULT_VOICE]["voice_id"]
MODEL_ID = VOICES[DEFAULT_VOICE]["model_id"]
SETTINGS = VOICES[DEFAULT_VOICE]["settings"]
ATEMPO = 1.03                               # channel.gazibeya.json, applied by the engine
BEAT1_WINDOW = (2.0, 3.0)
RETRY_BACKOFF = (2, 8, 30)


def _key() -> str:
    return os.environ.get("ELEVENLABS_API_KEY", "proxy-injected")


def voice_for(ep: dict) -> str:
    if ep.get("voice"):
        return ep["voice"]
    return "asmaa" if str(ep.get("id", "")).startswith("gzb_") else DEFAULT_VOICE


def synth(text: str, voice: str = DEFAULT_VOICE) -> bytes:
    v = VOICES[voice]
    payload = {"text": text, "model_id": v["model_id"], "seed": SEED, "language_code": "ar"}
    if v["settings"] is not None:
        payload["voice_settings"] = v["settings"]
    body = json.dumps(payload).encode()
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{v['voice_id']}?output_format=mp3_44100_192"
    last: Exception | None = None
    for attempt, wait in enumerate((0,) + RETRY_BACKOFF):
        if wait:
            time.sleep(wait)
        req = urllib.request.Request(url, data=body, method="POST",
                                     headers={"xi-api-key": _key(), "Content-Type": "application/json", "Accept": "audio/mpeg"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            msg = e.read()[:300].decode("utf-8", "replace")
            last = RuntimeError(f"HTTP {e.code}: {msg}")
            if e.code in (400, 401, 403, 422):       # not transient: do not retry or re-bill
                break
        except (urllib.error.URLError, TimeoutError) as e:
            last = e
    raise RuntimeError(f"TTS failed: {last}")


def speech_seconds(wav: str) -> float:
    """Length of the clip with leading/trailing silence trimmed, after the engine's atempo."""
    out = subprocess.run(
        ["ffmpeg", "-i", wav, "-af",
         "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
         "-f", "null", "-"], capture_output=True, text=True).stderr
    t = 0.0
    for line in out.splitlines():
        if "time=" in line:
            v = line.split("time=")[-1].split()[0]
            h, m, s = v.split(":")
            t = int(h) * 3600 + int(m) * 60 + float(s)
    return t / ATEMPO


def voice_episode(ep: dict, force: bool = False) -> dict:
    voice = voice_for(ep)
    v = VOICES[voice]
    report = {"id": ep["id"], "voice": voice, "chars": 0, "calls": 0, "beats": []}
    speeds = ep.get("beat_speed") or [1.0] * len(ep["beat_wavs"])
    for i, (text, wav) in enumerate(zip(ep.get("beats_say") or ep["beats"], ep["beat_wavs"]), 1):
        speed = float(speeds[i - 1])  # speed is applied locally with atempo (pitch kept), never through voice_settings
        wav_abs = os.path.join(ROOT, wav)
        os.makedirs(os.path.dirname(wav_abs), exist_ok=True)
        sig = hashlib.sha256((f"{v['voice_id']}|{v['model_id']}|{json.dumps(v['settings'])}|{SEED}|{text}" + (f"|tempo={speed}" if speed != 1.0 else "")).encode()).hexdigest()[:16]
        sig_path = wav_abs[:-4] + ".sig"
        if not force and os.path.exists(wav_abs) and os.path.exists(sig_path) and open(sig_path).read().strip() == sig:
            pass
        else:
            mp3 = synth(text, voice)
            tmp = wav_abs[:-4] + ".mp3"
            open(tmp, "wb").write(mp3)
            subprocess.run(["ffmpeg", "-y", "-i", tmp] + (["-af", f"atempo={speed}"] if speed != 1.0 else []) + ["-ar", "48000", "-ac", "1", wav_abs], check=True, capture_output=True)
            os.remove(tmp)
            open(sig_path, "w").write(sig)
            report["chars"] += len(text)
            report["calls"] += 1
            os.makedirs(os.path.join(ROOT, "output"), exist_ok=True)
            with open(os.path.join(ROOT, "output", "tts_usage.jsonl"), "a", encoding="utf-8") as f:
                f.write(json.dumps({"id": ep["id"], "beat": i, "chars": len(text), "model": v["model_id"],
                                    "voice": v["voice_id"], "at": time.strftime("%Y-%m-%dT%H:%M:%S")}) + "\n")
        report["beats"].append(round(speech_seconds(wav_abs), 2))
    b1 = report["beats"][0]
    report["beat1_ok"] = BEAT1_WINDOW[0] <= b1 <= BEAT1_WINDOW[1]
    return report


def main() -> int:
    force = "--force" in sys.argv
    paths = [a for a in sys.argv[1:] if not a.startswith("--")]
    bad = 0
    for p in paths:
        data = json.load(open(p, encoding="utf-8"))
        for ep in data if isinstance(data, list) else [data]:
            try:
                r = voice_episode(ep, force)
            except Exception as exc:  # noqa: BLE001
                print(f"FAIL {ep['id']}: {exc}")
                bad += 1
                continue
            flag = "" if r["beat1_ok"] else f"  << beat 1 outside {BEAT1_WINDOW}s"
            print(f"{r['id']}: beats {r['beats']}s, billed {r['chars']} chars in {r['calls']} calls{flag}")
            bad += 0 if r["beat1_ok"] else 1
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
