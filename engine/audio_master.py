"""Audio mastering: voice tightening, ducking, synced SFX, and -14 LUFS loudnorm."""

from __future__ import annotations

import json
import subprocess
import wave
import numpy as np


def tighten_voiceover(src_wav: str, out_wav: str, atempo: float = 1.12) -> tuple[np.ndarray, int]:
    """Trim dead silences and apply clean tempo tightening."""
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", src_wav,
            "-af", f"silenceremove=start_periods=1:start_silence=0.04:start_threshold=-45dB:stop_periods=-1:stop_duration=0.16:stop_threshold=-45dB,atempo={atempo}",
            "-ar", "48000", "-ac", "2", out_wav,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    with wave.open(out_wav, "rb") as wf:
        sr = wf.getframerate()
        stereo = (np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0).reshape(-1, 2)
    return stereo, sr



def build_locked_beat_voiceover(
    beat_wavs: list[str],
    out_wav: str,
    atempo: float = 1.03,
    pause_s: float = 0.22,
    vo_boost: bool = True,
) -> tuple[np.ndarray, int, list[tuple[float, float, int]], list[list[float]]]:
    """V1.2 Locked-Sync: trim & boost each beat TTS clip separately, then join with exact pauses."""
    sr = 48000
    comp = ",acompressor=threshold=-18dB:ratio=3:attack=5:release=60,volume=1.55" if vo_boost else ""
    af = (
        f"silenceremove=start_periods=1:start_silence=0.02:start_threshold=-38dB:"
        f"stop_periods=-1:stop_duration=0.18:stop_threshold=-42dB,areverse,"
        f"silenceremove=start_periods=1:start_silence=0.02:start_threshold=-38dB,areverse,"
        f"atempo={atempo}{comp}"
    )
    beat_arrays: list[np.ndarray] = []
    beat_gaps_local: list[list[float]] = []
    for bi, b_src in enumerate(beat_wavs):
        b_dst = out_wav.replace(".wav", f"_b{bi+1}_locked.wav")
        subprocess.run(
            ["ffmpeg", "-y", "-i", b_src, "-af", af, "-ar", str(sr), "-ac", "2", b_dst],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        with wave.open(b_dst, "rb") as wf:
            arr_b = (np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0).reshape(-1, 2)
        env_b = np.abs(arr_b).mean(axis=1)
        sm_b = np.convolve(env_b, np.ones(int(sr * 0.03)) / int(sr * 0.03), mode="same")
        nz = np.where(sm_b >= max(0.015, float(sm_b.max()) * 0.08))[0]
        if len(nz) > 0:
            arr_b = arr_b[:min(len(arr_b), int(nz[-1] + 0.06 * sr))]
        dur_b = len(arr_b) / sr
        env_b = np.abs(arr_b).mean(axis=1)
        sm_b = np.convolve(env_b, np.ones(int(sr * 0.03)) / int(sr * 0.03), mode="same")
        sil_b = sm_b < max(0.012, float(sm_b.max()) * 0.07)
        lgaps: list[float] = []
        in_g, g0 = False, 0
        for idx_s, val in enumerate(sil_b):
            if val and not in_g:
                in_g, g0 = True, idx_s
            elif not val and in_g:
                in_g = False
                if (idx_s - g0) / sr >= 0.07 and 0.35 < (g0 + idx_s) / (2 * sr) < dur_b - 0.35:
                    lgaps.append((g0 + idx_s) / (2 * sr))
        beat_arrays.append(arr_b)
        beat_gaps_local.append(lgaps)

    pause_arr = np.zeros((int(round(pause_s * sr)), 2), dtype=np.float32)
    parts: list[np.ndarray] = []
    beat_bounds: list[tuple[float, float, int]] = []
    cur_t = 0.0
    for bi, arr_b in enumerate(beat_arrays):
        db = len(arr_b) / sr
        beat_bounds.append((cur_t, cur_t + db, bi))
        parts.append(arr_b)
        cur_t += db
        if bi < len(beat_arrays) - 1:
            parts.append(pause_arr)
            cur_t += pause_s

    v_stereo = np.vstack(parts)
    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes((np.clip(v_stereo, -0.99, 0.99) * 32767.0).astype(np.int16).tobytes())
    return v_stereo, sr, beat_bounds, beat_gaps_local


def master_audio_track(
    *,
    v_stereo: np.ndarray,
    sr: int,
    total_dur: float,
    music_src: str,
    music_offset: float,
    whoosh_times: list[float],
    boom_times: list[float],
    lock_times: list[float],
    cta_t: float,
    raw_mix_path: str,
    norm_mix_path: str,
    seed: int = 101,
) -> None:
    """Mix voice, ducked music, synced SFX, and normalize to -14 LUFS (two-pass)."""
    n_samples = int(round(total_dur * sr))
    voice = np.zeros((n_samples, 2), dtype=np.float32)
    vl = min(len(v_stereo), n_samples)
    voice[:vl] = v_stereo[:vl]

    tmp_music = raw_mix_path.replace("_raw_mix.wav", "_music_slice.wav")
    subprocess.run(
        ["ffmpeg", "-y", "-ss", str(music_offset), "-t", f"{total_dur + 0.5:.2f}", "-i", music_src, "-vn", "-ar", str(sr), "-ac", "2", tmp_music],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    with wave.open(tmp_music, "rb") as wf:
        m_stereo = (np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0).reshape(-1, 2)
    music = np.zeros((n_samples, 2), dtype=np.float32)
    ml = min(len(m_stereo), n_samples)
    music[:ml] = m_stereo[:ml]

    v_mono = np.abs(voice).mean(axis=1)
    win = int(sr * 0.08)
    v_env = np.clip(np.convolve(v_mono, np.ones(win) / win, mode="same") / (v_mono.max() * 0.25 + 1e-6), 0.0, 1.0)
    duck = 0.35 - 0.18 * v_env
    t_arr = np.arange(n_samples) / sr
    cta_dip = np.where(t_arr >= cta_t, np.maximum(0.32, 1.0 - (t_arr - cta_t) * 3.0), 1.0)
    fade_in = np.minimum(1.0, np.arange(n_samples) / (0.22 * sr))
    fade_out = np.minimum(1.0, np.arange(n_samples)[::-1] / (0.50 * sr))
    music *= (duck * cta_dip * fade_in * fade_out)[:, None]

    sfx = np.zeros((n_samples, 2), dtype=np.float32)

    def add_whip_whoosh(t0: float, dur: float = 0.16, gain: float = 0.27, bright: float = 1650.0) -> None:
        i0 = int(t0 * sr)
        n = int(dur * sr)
        if i0 < 0 or i0 + n > n_samples:
            return
        t = np.linspace(0, dur, n)
        env = np.maximum(0.0, np.sin(np.pi * t / dur)) ** 1.8
        noise = np.random.default_rng(int(t0 * 1000) + seed).normal(0, 1, n)
        k1 = max(2, int(sr / bright))
        k2 = max(4, int(sr / (bright * 0.25)))
        band = (np.convolve(noise, np.ones(k1) / k1, mode="same") - np.convolve(noise, np.ones(k2) / k2, mode="same")) * env * gain
        sfx[i0:i0 + n, 0] += band
        sfx[i0:i0 + n, 1] += band * 0.95

    def add_boom(t0: float, dur: float = 0.95, f0: float = 72.0, f1: float = 28.0, gain: float = 0.50) -> None:
        i0 = int(t0 * sr)
        n = int(dur * sr)
        if i0 < 0 or i0 + n > n_samples:
            return
        t = np.linspace(0, dur, n)
        freq = f1 + (f0 - f1) * np.exp(-t * 5.5)
        boom = np.sin(2 * np.pi * np.cumsum(freq) / sr) * np.exp(-t * 3.8) * np.minimum(1.0, t / 0.008) * gain
        sfx[i0:i0 + n, 0] += boom
        sfx[i0:i0 + n, 1] += boom

    def add_electronic_lock(t0: float, gain: float = 0.36) -> None:
        i0 = int(t0 * sr)
        n = int(0.34 * sr)
        if i0 < 0 or i0 + n > n_samples:
            return
        t = np.linspace(0, 0.34, n)
        f1 = 1400.0 + 1000.0 * (t / 0.07)
        s1 = np.where(t < 0.07, np.sin(2 * np.pi * np.cumsum(f1) / sr) * np.exp(-t * 18.0) * 0.55, 0.0)
        t2 = np.maximum(0.0, t - 0.07)
        click = np.where(t >= 0.07, (np.sin(2 * np.pi * 3800 * t2) * 0.4 + np.sin(2 * np.pi * 2850 * t2) * 0.55) * np.exp(-t2 * 32.0), 0.0)
        hum = np.where(t >= 0.07, np.sin(2 * np.pi * 180 * t2) * np.exp(-t2 * 14.0) * 0.35, 0.0)
        sig = (s1 + click + hum) * gain
        sfx[i0:i0 + n, 0] += sig
        sfx[i0:i0 + n, 1] += sig

    for wt in whoosh_times:
        add_whip_whoosh(max(0.04, wt - 0.08))
    for bt in boom_times:
        add_boom(bt)
    for lt in lock_times:
        add_electronic_lock(lt)

    mix = np.tanh(np.nan_to_num(voice * 1.12 + music + sfx) * 1.02)
    pcm = (np.clip(mix, -0.99, 0.99) * 32767.0).astype(np.int16)
    with wave.open(raw_mix_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

    p1 = subprocess.run(
        ["ffmpeg", "-y", "-i", raw_mix_path, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    stats = json.loads(p1.stderr[p1.stderr.rfind("{"):p1.stderr.rfind("}") + 1])
    af = (
        f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:offset={stats['target_offset']}:linear=true"
    )
    subprocess.run(["ffmpeg", "-y", "-i", raw_mix_path, "-af", af, "-ar", "48000", norm_mix_path], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
