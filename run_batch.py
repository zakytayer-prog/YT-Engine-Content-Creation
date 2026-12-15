"""Universal CLI entrypoint for YouTube Shorts Cinema Engine (V1.2)."""

from __future__ import annotations

import argparse
import json
import math
import os
from engine.tn_blueprint import automate_short_prebuild, format_v12_title
from engine.audio_master import tighten_voiceover, build_locked_beat_voiceover, master_audio_track
from engine.cinema_renderer import render_cinema_video
from engine.exporter import write_srt, write_schedule_pack


def run(channel_path: str, episodes_path: str, out_dir: str, int_dir: str) -> None:
    with open(channel_path, encoding="utf-8") as f:
        channel_cfg = json.load(f)
    with open(episodes_path, encoding="utf-8") as f:
        episodes = json.load(f)

    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(int_dir, exist_ok=True)

    lead_rules = channel_cfg.get("lead_hashtag_rules")
    default_tag = channel_cfg.get("default_lead_hashtag", "#facts")
    auto_hashtag = channel_cfg.get("auto_hashtag_title", True)
    zero_spoken_cta = channel_cfg.get("zero_spoken_cta", True)

    for idx, ep in enumerate(episodes, 1):
        eid, slug = ep["id"], ep["slug"]
        tight_wav = os.path.join(int_dir, f"{eid}_tight.wav")
        beat_words = [b.split() for b in ep["beats"]]
        script_flat = " ".join(ep["beats"])
        if auto_hashtag:
            ep["title"] = format_v12_title(ep["title"], script_flat, rules=lead_rules, default_tag=default_tag)

        if ep.get("beat_wavs"):
            v_stereo, sr, b_bounds, b_gaps = build_locked_beat_voiceover(
                ep["beat_wavs"], tight_wav,
                atempo=channel_cfg.get("atempo", 1.03),
                pause_s=channel_cfg.get("beat_pause_s", 0.22),
                vo_boost=channel_cfg.get("vo_boost", True),
            )
            v_dur = len(v_stereo) / sr
            total_dur = round(v_dur + 0.34, 2)
            beat_spans = [(st, en, beat_words[bi], bi) for st, en, bi in b_bounds]
            phrases = []
            for st, en, bw, bi in beat_spans:
                default_last_col = "#FF1E42" if zero_spoken_cta else ep.get("cta_color", "#2ECC71")
                body_col = channel_cfg.get("caption_color")
                if body_col:  # brand channels: one cream for beats 1-3, the accent only on the loop closer
                    col = ep.get("cta_color", default_last_col) if bi == len(beat_spans) - 1 else body_col
                else:
                    col = "#F5B82E" if bi == 0 else (ep.get("cta_color", default_last_col) if bi == len(beat_spans) - 1 else "#38BDF8")
                clauses, cur_cl = [], []
                for w in bw:
                    cur_cl.append(w)
                    if (w.endswith((",", ".", "?", "!", "،", "؟", "؛", ":")) and len(cur_cl) >= 3) or len(cur_cl) >= 9:
                        clauses.append(cur_cl); cur_cl = []
                if cur_cl:
                    if clauses and len(cur_cl) <= 2:
                        clauses[-1].extend(cur_cl)
                    else:
                        clauses.append(cur_cl)
                dur_b = en - st
                cw = [sum(max(2, len(w.strip(".,?!'—،؟؛:"))) for w in cl) for cl in clauses]
                tot_w, c_splits, acc_w, lgaps = sum(cw), [0.0], 0, b_gaps[bi]
                for wv in cw[:-1]:
                    acc_w += wv
                    exp_t = (acc_w / tot_w) * dur_b
                    best_g = min(lgaps, key=lambda g: abs(g - exp_t)) if lgaps else exp_t
                    c_splits.append(best_g if (lgaps and abs(best_g - exp_t) <= 0.85 and best_g > c_splits[-1] + 0.45) else exp_t)
                c_splits.append(dur_b)
                # never flash a clause for under 0.6s: fold it into its neighbour
                ci = 1
                while len(clauses) > 1 and ci < len(c_splits):
                    k = ci - 1
                    if c_splits[ci] - c_splits[k] < 0.6:
                        j = k - 1 if k > 0 else k + 1
                        lo, hi = min(j, k), max(j, k)
                        clauses[lo:hi + 1] = [clauses[lo] + clauses[hi]]
                        del c_splits[hi]
                        ci = 1
                    else:
                        ci += 1
                for ci, cl in enumerate(clauses):
                    phrases.append((st + c_splits[ci], st + c_splits[ci + 1], cl, col))
        else:
            v_stereo, sr = tighten_voiceover(ep["voice_wav"], tight_wav, atempo=channel_cfg.get("atempo", 1.03))
            v_dur = len(v_stereo) / sr
            total_dur = round(v_dur + 0.34, 2)
            total_words = sum(len(w) for w in beat_words)
            beat_spans, ct = [], 0.0
            for bi, bw in enumerate(beat_words):
                bd = (len(bw) / total_words) * v_dur
                beat_spans.append((ct, ct + bd, bw, bi))
                ct += bd
            phrases = []
            for st, en, bw, bi in beat_spans:
                default_last_col = "#FF1E42" if zero_spoken_cta else ep.get("cta_color", "#2ECC71")
                col = "#F5B82E" if bi == 0 else (ep.get("cta_color", default_last_col) if bi == len(beat_spans) - 1 else "#38BDF8")
                chunks = [bw[i:i + 5] for i in range(0, len(bw), 5)]
                c_tot = sum(len(c) for c in chunks)
                t0 = st
                for c in chunks:
                    cd = (len(c) / c_tot) * (en - st)
                    phrases.append((t0, t0 + cd, c, col))
                    t0 += cd

        write_srt(phrases, os.path.join(out_dir, f"{eid}_{slug}.srt"))

        flip_t, cta_t, pop_t = beat_spans[1][0], beat_spans[-1][0], 0.85
        shots = []
        for bi, (st, en, _, _) in enumerate(beat_spans):
            sc = ep["scenes"][min(bi, len(ep["scenes"]) - 1)]
            last_mode = "loop" if zero_spoken_cta else "cta"
            mode = "warm" if bi == 0 else (last_mode if bi == len(beat_spans) - 1 else ("cold" if bi == 1 else "noir"))
            if bi > 0 and sc == ep["scenes"][min(bi - 1, len(ep["scenes"]) - 1)]:
                mode = prev_mode  # one clip across two beats keeps one grade, so it reads as one shot
            prev_mode = mode
            if bi == 0 and 2.0 <= (en - st) <= 3.0:
                shots.append((st, en, sc, 1.03, 1.20, 0.50, 0.46, 0.50, 0.42, mode, 0))
            elif bi == 0 and (en - st) > 3.0:
                b1_cut = min(2.65, max(2.15, (en - st) * 0.5))
                shots.append((st, st + b1_cut, sc, 1.03, 1.18, 0.50, 0.46, 0.50, 0.42, mode, 0))
                rem_st, rem_dur = st + b1_cut, (st + (en - st)) - (st + b1_cut)
                n_rem = max(1, math.ceil(rem_dur / 1.85))
                sub_d = rem_dur / n_rem
                for si in range(n_rem):
                    sst = rem_st + si * sub_d
                    sen = rem_st + (si + 1) * sub_d
                    whip_dir = 1 if si % 2 == 0 else -1
                    shots.append((sst, sen, sc, 1.05 + 0.06 * si, 1.19 + 0.06 * si, 0.50, 0.46, 0.50, 0.42, mode, whip_dir))
            else:
                n_sub = max(1, math.ceil((en - st) / 1.85))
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
            script_text=script_flat,
            lead_hashtag_rules=lead_rules,
            default_lead_hashtag=default_tag,
            auto_format_title=False,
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
            episode={**ep, "_beat_starts": [bs[0] for bs in beat_spans]},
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
        print(f"[OK] {eid}_{slug}.mp4 ({total_dur:.2f}s, {len(shots)} cuts) -> {ep['title']}")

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
