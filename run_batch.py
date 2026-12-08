"""Universal CLI entrypoint for YouTube Shorts Cinema Engine."""

from __future__ import annotations

import argparse
import json
import math
import os
from engine.tn_blueprint import automate_short_prebuild
from engine.audio_master import tighten_voiceover, master_audio_track
from engine.cinema_renderer import render_cinema_video
from engine.exporter import write_srt, write_schedule_pack


def run(channel_path: str, episodes_path: str, out_dir: str, int_dir: str) -> None:
    with open(channel_path, encoding="utf-8") as f:
        channel_cfg = json.load(f)
    with open(episodes_path, encoding="utf-8") as f:
        episodes = json.load(f)

    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(int_dir, exist_ok=True)

    for idx, ep in enumerate(episodes, 1):
        eid, slug = ep["id"], ep["slug"]
        tight_wav = os.path.join(int_dir, f"{eid}_tight.wav")
        v_stereo, sr = tighten_voiceover(ep["voice_wav"], tight_wav, atempo=channel_cfg.get("atempo", 1.12))
        v_dur = len(v_stereo) / sr
        total_dur = round(v_dur + 0.40, 2)

        beat_words = [b.split() for b in ep["beats"]]
        total_words = sum(len(w) for w in beat_words)
        beat_spans, ct = [], 0.0
        for bi, bw in enumerate(beat_words):
            bd = (len(bw) / total_words) * v_dur
            beat_spans.append((ct, ct + bd, bw, bi))
            ct += bd

        b0_en = min(2.75, max(2.15, beat_spans[0][1]))
        beat_spans[0] = (0.0, b0_en, beat_spans[0][2], 0)
        rem, rem_w, c2 = v_dur - b0_en, sum(len(beat_spans[i][2]) for i in range(1, len(beat_spans))), b0_en
        for i in range(1, len(beat_spans)):
            d2 = (len(beat_spans[i][2]) / rem_w) * rem
            beat_spans[i] = (c2, c2 + d2, beat_spans[i][2], i)
            c2 += d2

        phrases = []
        for st, en, bw, bi in beat_spans:
            col = "#F5B82E" if bi == 0 else (ep["cta_color"] if bi == len(beat_spans) - 1 else "#38BDF8")
            chunks = [bw[i:i + 5] for i in range(0, len(bw), 5)]
            c_tot = sum(len(c) for c in chunks)
            t0 = st
            for c in chunks:
                cd = (len(c) / c_tot) * (en - st)
                phrases.append((t0, t0 + cd, c, col))
                t0 += cd

        write_srt(phrases, os.path.join(out_dir, f"{eid}_{slug}.srt"))

        flip_t, cta_t, pop_t = beat_spans[1][0], beat_spans[-1][0], 1.10
        shots = []
        for bi, (st, en, _, _) in enumerate(beat_spans):
            sc = ep["scenes"][min(bi, len(ep["scenes"]) - 1)]
            mode = "warm" if bi == 0 else ("cta" if bi == len(beat_spans) - 1 else ("cold" if bi == 1 else "noir"))
            n_sub = max(1, math.ceil((en - st) / 2.4))
            sub_d = (en - st) / n_sub
            for si in range(n_sub):
                sst = st + si * sub_d
                sen = (st + (si + 1) * sub_d) if not (bi == len(beat_spans) - 1 and si == n_sub - 1) else total_dur
                z0 = 1.03 + 0.08 * si
                whip_dir = (1 if (bi + si) % 2 == 0 else -1) if (bi > 0 or si > 0) else 0
                shots.append((sst, sen, sc, z0, z0 + 0.14, 0.50, 0.46, 0.50, 0.42, mode, whip_dir))

        interrupts = [sh[0] for sh in shots[1:]]
        whooshes = [sh[0] for sh in shots[1:] if sh[-1] != 0]
        automate_short_prebuild(
            brand_name=channel_cfg["channel_name"],
            title=ep["title"],
            thumbnail_text=ep["thumbnail_text"],
            archetype=ep["archetype"],
            subject_setup=ep["subject_setup"],
            focal_tension=ep["focal_tension"],
            interrupt_times=interrupts,
            whoosh_times=whooshes,
            total_dur=total_dur,
        )

        raw_mix = os.path.join(int_dir, f"{eid}_raw_mix.wav")
        norm_wav = os.path.join(int_dir, f"{eid}_norm_mix.wav")
        master_audio_track(
            v_stereo=v_stereo,
            sr=sr,
            total_dur=total_dur,
            music_src=channel_cfg["music_track"],
            music_offset=ep.get("music_offset", 0.0),
            whoosh_times=whooshes,
            boom_times=[flip_t, cta_t],
            lock_times=[pop_t],
            cta_t=cta_t,
            raw_mix_path=raw_mix,
            norm_mix_path=norm_wav,
            seed=idx * 100,
        )

        render_cinema_video(
            channel_cfg=channel_cfg,
            episode=ep,
            shots=shots,
            phrases=phrases,
            total_dur=total_dur,
            flip_t=flip_t,
            cta_t=cta_t,
            pop_t=pop_t,
            norm_wav=norm_wav,
            vid_no_audio=os.path.join(int_dir, f"{eid}_video_only.mp4"),
            out_mp4=os.path.join(out_dir, f"{eid}_{slug}.mp4"),
            seed=idx * 100,
        )
        print(f"[OK] {eid}_{slug}.mp4 ({total_dur:.2f}s, {len(shots)} cuts)")

    write_schedule_pack(out_dir, channel_cfg, episodes)
    print("Batch complete.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--channel", required=True)
    p.add_argument("--episodes", required=True)
    p.add_argument("--out", default="output")
    p.add_argument("--int", default="intermediate")
    args = p.parse_args()
    run(args.channel, args.episodes, args.out, args.int)
