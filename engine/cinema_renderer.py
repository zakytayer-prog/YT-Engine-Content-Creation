"""Universal 9:16 30fps cinema renderer with 2.5D motion layers, animated clip support, and LTR/RTL captions."""

from __future__ import annotations

import functools
import math
import os
import re
import subprocess
from typing import Any
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
VIDEO_EXTS = (".mp4", ".mov", ".webm", ".mkv", ".avi")


def apply_grade(img_pil: Image.Image, mode: str) -> Image.Image:
    arr = np.asarray(img_pil, dtype=np.float32)
    if mode == "warm":
        arr[..., 0] = np.clip(arr[..., 0] * 1.08 + 5, 0, 255)
        arr[..., 1] = np.clip(arr[..., 1] * 1.02 + 2, 0, 255)
        arr[..., 2] = np.clip(arr[..., 2] * 0.88 - 3, 0, 255)
    elif mode in ("cold", "noir"):
        # palette-faithful: desaturate toward the brand's ink/cream axis, no blue or teal push
        lum = arr @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
        arr = arr * 0.55 + lum[..., None] * 0.45
        arr = arr * np.array([1.0, 0.985, 0.955], dtype=np.float32)
        arr = np.clip((arr - 128) * 1.10 + 120, 0, 255)
    elif mode in ("cta", "loop"):
        arr = np.clip((arr - 128) * 1.16 + 116, 0, 255) * 0.88
    return Image.fromarray(arr.astype(np.uint8), "RGB")


SCENE_W, SCENE_H = 1440, 2560
CAP_CX, CAP_CY, CAP_MAX_W, CAP_LINE_H = 490, 1055, 900, 72


@functools.lru_cache(maxsize=64)
def _font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


@functools.lru_cache(maxsize=512)
def _layout_cached(text: str, font_path: str, size: int, max_w: float) -> tuple[int, tuple[str, ...]]:
    font, lines = layout_rtl_caption(ImageDraw.Draw(Image.new("RGB", (8, 8))), text, font_path, size=size, max_w=max_w)
    return font.size, tuple(lines)


def load_still(path: str) -> Image.Image:
    """Load a still as 1440x2560: scale to cover, then centre-crop (same as get_anim_frames). Never stretches."""
    im = Image.open(path).convert("RGB")
    sw, sh = im.size
    scale = max(SCENE_W / sw, SCENE_H / sh)
    nw, nh = max(SCENE_W, round(sw * scale)), max(SCENE_H, round(sh * scale))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x0, y0 = (nw - SCENE_W) // 2, (nh - SCENE_H) // 2
    return im.crop((x0, y0, x0 + SCENE_W, y0 + SCENE_H))


def wrap_rtl(draw: ImageDraw.ImageDraw, words: list[str], font: ImageFont.FreeTypeFont, max_w: float) -> list[list[str]] | None:
    """Greedy wrap of words (logical order) into lines no wider than max_w. None if a single word is too wide."""
    lines: list[list[str]] = []
    cur: list[str] = []
    for w in words:
        trial = cur + [w]
        if draw.textlength(" ".join(trial), font=font, direction="rtl") <= max_w:
            cur = trial
        elif not cur:
            return None
        else:
            lines.append(cur)
            cur = [w]
    if cur:
        lines.append(cur)
    return lines


def layout_rtl_caption(draw: ImageDraw.ImageDraw, text: str, font_path: str, size: int = 56, max_w: float = CAP_MAX_W, max_lines: int = 2, min_size: int = 40) -> tuple[ImageFont.FreeTypeFont, list[str]]:
    """Fit an Arabic clause into at most max_lines lines of max_w px; steps the size down only if two lines are not enough."""
    words = text.split()
    for sz in range(size, min_size - 1, -2):
        font = _font(font_path, sz)
        lines = wrap_rtl(draw, words, font, max_w)
        if lines is not None and len(lines) <= max_lines:
            if len(lines) == 2:  # balance: move words down while the top line stays the longer one
                a, b = lines
                while len(a) > 1 and draw.textlength(" ".join(a[-1:] + b), font=font, direction="rtl") <= draw.textlength(" ".join(a[:-1]), font=font, direction="rtl"):
                    a, b = a[:-1], a[-1:] + b
                lines = [a, b]
            return font, [" ".join(l) for l in lines]
    font = _font(font_path, min_size)
    return font, [" ".join(l) for l in (wrap_rtl(draw, words, font, max_w) or [words])][:max_lines]


def caption_fits(text: str, font_path: str, max_w: float = CAP_MAX_W) -> bool:
    """True if the clause fits the frame in two lines at the minimum size (used by the .srt / done check)."""
    d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    font, lines = layout_rtl_caption(d, text, font_path, max_w=max_w)
    return " ".join(lines).split() == text.split() and all(d.textlength(l, font=font, direction="rtl") <= max_w for l in lines)


def draw_rtl_caption(draw: ImageDraw.ImageDraw, text: str, font_path: str, rgb: tuple[int, int, int], size: int = 56,
                     label: str = "", font_label_path: str | None = None) -> None:
    """Draw an Arabic caption clause centred on (CAP_CX, CAP_CY), wrapped to <= CAP_MAX_W px, two lines max, in the clause colour.

    STYLE.md caption device: an uppercase mono [ LABEL ] above the line, and a thin hairline with one
    small orange dot at its centre under it."""
    fsize, lines = _layout_cached(text, font_path, size, CAP_MAX_W)
    font = _font(font_path, fsize)
    lh = round(CAP_LINE_H * font.size / 56)
    y0 = CAP_CY - (len(lines) - 1) * lh / 2.0
    widths = [draw.textlength(l, font=font, direction="rtl") for l in lines]
    if label and font_label_path:
        fl = _font(font_label_path, 26)
        draw.text((CAP_CX, y0 - lh * 0.5 - 34), label, font=fl, fill=(236, 229, 218, 200), anchor="mm")
    for i, line in enumerate(lines):
        y = y0 + i * lh
        draw.text((CAP_CX + 3, y + 3), line, font=font, fill=(0, 0, 0, 225), anchor="mm", direction="rtl")
        draw.text((CAP_CX, y), line, font=font, fill=rgb + (255,), anchor="mm", direction="rtl")
    hy = y0 + (len(lines) - 1) * lh + lh * 0.5 + 22
    hw = min(max(widths) * 0.55, 420)
    draw.line((CAP_CX - hw / 2, hy, CAP_CX + hw / 2, hy), fill=(236, 229, 218, 150), width=2)
    if tuple(rgb) != (226, 87, 45):  # one orange point per layout: when the clause itself is orange, the dot stays off
        draw.ellipse((CAP_CX - 6, hy - 6, CAP_CX + 6, hy + 6), fill=(226, 87, 45, 255))


def get_anim_frames(path: str, max_sec: float = 20.0) -> np.ndarray:
    """Decode an animated host/avatar video clip into 30fps 1440x2560 RGB frames."""
    raw = subprocess.check_output(
        [
            "ffmpeg", "-y", "-ss", "0.0", "-t", f"{max_sec:.2f}", "-i", path,
            "-vf", f"fps={FPS},scale=1440:2560:force_original_aspect_ratio=increase,crop=1440:2560",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
        ],
        stderr=subprocess.DEVNULL,
    )
    return np.frombuffer(raw, dtype=np.uint8).reshape(-1, 2560, 1440, 3)


def render_cinema_video(
    *,
    channel_cfg: dict[str, Any],
    episode: dict[str, Any],
    shots: list[tuple[Any, ...]],
    phrases: list[tuple[float, float, list[str], str]],
    total_dur: float,
    flip_t: float,
    cta_t: float,
    pop_t: float,
    norm_wav: str,
    vid_no_audio: str,
    out_mp4: str,
    seed: int = 42,
) -> None:
    """Render 9:16 30fps video with snap-zooms, whip-pan blur, animated host clips, 2.5D motion, and captions."""
    total_frames = int(round(total_dur * FPS))
    direction = channel_cfg.get("text_direction", "ltr")
    font_bold = channel_cfg["font_bold"]
    font_reg = channel_cfg.get("font_regular", font_bold)
    brand_label = channel_cfg.get("brand_watermark_text", "")
    logo_path = channel_cfg.get("logo_watermark_png")
    fx_cfg = channel_cfg.get("motion_fx", {})
    enable_rain = fx_cfg.get("rain", False)
    enable_bokeh = fx_cfg.get("bokeh", True)
    enable_shake = fx_cfg.get("handheld_shake", True)

    font_cap = ImageFont.truetype(font_bold, 56)
    font_brand = ImageFont.truetype(font_reg, 22)
    font_stamp = ImageFont.truetype(channel_cfg.get("font_label", font_bold), 24)
    font_hud = ImageFont.truetype(font_bold, 34)
    logo_stamp = Image.open(logo_path).convert("RGBA").resize((76, 76), Image.Resampling.LANCZOS) if logo_path else None

    graded_cache: dict[tuple[str, str], Image.Image] = {}
    anim_cache: dict[str, np.ndarray] = {}
    clip_start: dict[str, float] = {}
    for _sh in shots:
        clip_start.setdefault(_sh[2], _sh[0])

    def get_scene_image(scene_path: str, t: float, shot_st: float, mode: str) -> Image.Image:
        if os.path.splitext(scene_path)[1].lower() in VIDEO_EXTS:
            if scene_path not in anim_cache:
                anim_cache[scene_path] = get_anim_frames(scene_path)
            frames = anim_cache[scene_path]
            # A clip can span several shots (gzb_004: one move across beats 1 and 2). It plays from the
            # first shot that uses it and runs on through later cuts; past its end it holds the last frame.
            t0 = clip_start.get(scene_path, shot_st)
            f_idx = min(int(round(max(0.0, t - t0) * FPS)), len(frames) - 1)
            return apply_grade(Image.fromarray(frames[f_idx], "RGB"), mode)
        key = (scene_path, mode)
        if key not in graded_cache:
            im = load_still(scene_path)
            graded_cache[key] = apply_grade(im, mode)
        return graded_cache[key].copy()

    yy, xx = np.mgrid[0:H, 0:W]
    dx = (xx - W / 2.0) / (W / 2.0)
    dy = (yy - H / 2.0) / (H / 2.0)
    vig = np.clip(1.0 - 0.43 * np.maximum(0.0, dx**2 + (dy * 0.85)**2 - 0.33), 0.33, 1.0)
    vig_mask = (vig * np.clip(yy / 145.0, 0.50, 1.0) * np.clip((H - yy) / 165.0, 0.40, 1.0))[..., None]
    scrim = np.ones((H, W, 1), dtype=np.float32)
    scrim[:, :, 0] = 1.0 - 0.45 * np.exp(-((np.abs(yy - 1065.0) / 150.0)**2) * 1.8)
    grain_tile = np.random.default_rng(seed + 10).normal(0.0, 2.8, (H, W, 1)).astype(np.float32)

    m_rng = np.random.default_rng(seed + 20)
    mx0, my0 = m_rng.uniform(0, W, 36), m_rng.uniform(150, H - 250, 36)
    mvx, mvy = m_rng.uniform(-14, 14, 36), m_rng.uniform(-24, -8, 36)
    mr, ma = m_rng.uniform(1.2, 3.0, 36), m_rng.uniform(0.18, 0.46, 36)

    b_rng = np.random.default_rng(seed + 30)
    bok_x0, bok_y0 = b_rng.uniform(0, W, 12), b_rng.uniform(150, H - 200, 12)
    bvx, bvy = b_rng.uniform(-32, 32, 12), b_rng.uniform(-48, -16, 12)
    br, ba = b_rng.uniform(14, 32, 12), b_rng.uniform(0.05, 0.13, 12)

    r_rng = np.random.default_rng(seed + 40)
    rx0, ry0 = r_rng.uniform(0, W + 200, 60), r_rng.uniform(0, H, 60)
    rspd, rlen = r_rng.uniform(1350, 2100, 60), r_rng.uniform(45, 95, 60)
    ra = r_rng.uniform(35, 95, 60).astype(int)

    callout = episode.get("callout")
    proc = subprocess.Popen(
        [
            "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
            "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS), "-i", "-",
            "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-maxrate", "2400k", "-bufsize", "4800k", "-pix_fmt", "yuv420p",
            vid_no_audio,
        ],
        stdin=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )

    for fi in range(total_frames):
        t = fi / FPS
        # The shot that started most recently. Breath pauses between beats fall between shots;
        # they hold the current shot instead of flashing the last one (shots[-1]).
        cur_sh = shots[0]
        for sh in shots:
            if sh[0] <= t:
                cur_sh = sh
            else:
                break
        st, en, sc_path, z0, z1, cx0, cy0, cx1, cy1, mode, whip_dir = cur_sh
        u = np.clip((t - st) / max(0.01, en - st), 0.0, 1.0)
        ue = 1.0 - (1.0 - u) ** 2.6

        src = get_scene_image(sc_path, t, st, mode)
        sw, sh_h = src.size

        if callout and sc_path == callout["scene_path"] and t >= pop_t:
            sd = ImageDraw.Draw(src, "RGBA")
            bx0, by0, bx1, by1 = callout["box"]
            sd.rounded_rectangle((bx0, by0, bx1, by1), radius=18, outline=(226, 87, 45, 235), width=5)
            kw = {"direction": direction} if direction == "rtl" else {}
            sd.text(((bx0 + bx1) // 2, by0 - 30), callout["label"], font=font_hud, fill=(236, 229, 218, 255), anchor="mm", **kw)

        sx = (math.sin(t * 7.3) * 4.5 + math.cos(t * 13.1) * 2.0) if enable_shake else math.sin(t * 1.7) * 3.5
        sy = (math.cos(t * 6.1) * 3.5 + math.sin(t * 11.7) * 1.8) if enable_shake else math.cos(t * 1.3) * 2.5
        z = z0 + (z1 - z0) * ue + (0.005 * math.sin(t * 2.8) if enable_shake else 0.0)
        whip_dx = whip_dir * (1.0 - (t - st) / 0.13) * 230.0 if (whip_dir != 0 and (t - st) < 0.13) else 0.0
        cx = (cx0 + (cx1 - cx0) * ue) * sw + sx + whip_dx
        cy = (cy0 + (cy1 - cy0) * ue) * sh_h + sy
        cw, ch = sw / z, sh_h / z
        x0 = np.clip(cx - cw / 2.0, 0.0, sw - cw)
        y0 = np.clip(cy - ch / 2.0, 0.0, sh_h - ch)

        frame_pil = src.transform((W, H), Image.Transform.AFFINE, (cw / W, 0.0, x0, 0.0, ch / H, y0), resample=Image.Resampling.BICUBIC)
        if whip_dir != 0 and (t - st) < 0.10:
            frame_pil = frame_pil.filter(ImageFilter.GaussianBlur(radius=5.0))

        arr = np.asarray(frame_pil, dtype=np.float32)
        if flip_t <= t < flip_t + 0.11:
            fl = (1.0 - (t - flip_t) / 0.11) * 115.0
            arr = np.clip(arr + np.array([fl * 0.93, fl * 0.90, fl * 0.85]), 0, 255)
        elif cta_t <= t < cta_t + 0.10:
            fl = (1.0 - (t - cta_t) / 0.10) * 85.0
            arr = np.clip(arr + fl, 0, 255)

        grain = np.roll(np.roll(grain_tile, (fi * 17) % W, axis=1), (fi * 29) % H, axis=0)
        arr = np.clip(arr * vig_mask * scrim + grain, 0, 255)
        frame_pil = Image.fromarray(arr.astype(np.uint8), "RGB")
        if logo_stamp:
            frame_pil.paste(logo_stamp, (W // 2 - 38, 158), logo_stamp)
        draw = ImageDraw.Draw(frame_pil, "RGBA")

        if enable_rain and t < cta_t:
            for ri in range(60):
                ry = (ry0[ri] + rspd[ri] * t) % (H + 120) - 60
                rx = (rx0[ri] - rspd[ri] * 0.14 * t) % (W + 100) - 50
                draw.line((rx, ry, rx - rlen[ri] * 0.14, ry + rlen[ri]), fill=(180, 215, 250, int(ra[ri])), width=2)

        if enable_bokeh:
            for bki in range(12):
                bx = (bok_x0[bki] + bvx[bki] * t) % W
                by = (bok_y0[bki] + bvy[bki] * t) % H
                bcol = (236, 229, 218, int(ba[bki] * 200))
                draw.ellipse((bx - br[bki], by - br[bki], bx + br[bki], by + br[bki]), fill=bcol)

        for mi in range(36):
            mx = (mx0[mi] + mvx[mi] * t) % W
            my = (my0[mi] + mvy[mi] * t) % H
            col_m = (236, 229, 218, int(ma[mi] * 210))
            draw.ellipse((mx - mr[mi], my - mr[mi], mx + mr[mi], my + mr[mi]), fill=col_m)

        if brand_label and not logo_stamp:
            kw = {"direction": direction} if direction == "rtl" else {}
            draw.text((W // 2, 215), brand_label, font=font_brand, fill=(235, 240, 245, 170), anchor="mm", **kw)

        stxt = episode["stamp"]
        kw = {"direction": direction} if direction == "rtl" else {}
        tw = draw.textlength(stxt, font=font_stamp, **kw)
        draw.rounded_rectangle((W // 2 - tw / 2 - 22, 248, W // 2 + tw / 2 + 22, 294), radius=10, fill=(8, 12, 17, 200), outline=(236, 229, 218, 120), width=1)
        draw.text((W // 2, 271), stxt, font=font_stamp, fill=(236, 229, 218, 235), anchor="mm", **kw)

        ph = None
        for pst, pen, pwords, pcol in phrases:
            if pst <= t <= pen:
                wws_c = [max(2, len(w.strip(".,?!'—"))) for w in pwords]
                frac = np.clip((t - pst) / max(0.05, pen - pst), 0.0, 0.999) * sum(wws_c)
                acc_c, wi = 0.0, 0
                for idx_w, wv in enumerate(wws_c):
                    acc_c += wv
                    if frac < acc_c:
                        wi = idx_w
                        break
                ph = (pwords, wi, pcol)
                break
        if ph:
            words, wi, pcol = ph
            ac_rgb = tuple(int(pcol[k:k + 2], 16) for k in (1, 3, 5))
            if direction == "rtl":
                ptxt = re.sub(r"[.،؛!؟]", "", " ".join(words)).strip()
                labels = episode.get("labels") or []
                starts = episode.get("_beat_starts") or []
                bi = max([i for i, b0 in enumerate(starts) if b0 <= t + 1e-6] or [0])
                label = f"[ {labels[bi]} ]" if bi < len(labels) else ""
                draw_rtl_caption(draw, ptxt, font_bold, ac_rgb, label=label, font_label_path=channel_cfg.get("font_label"))
            else:
                lines = [list(enumerate(words))] if len(words) <= 3 else [list(enumerate(words[:(len(words) + 1) // 2])), [(i + (len(words) + 1) // 2, w) for i, w in enumerate(words[(len(words) + 1) // 2:])]]
                y_base = 1055 if len(lines) == 1 else 1020
                for li, line_items in enumerate(lines):
                    sp_w = draw.textlength(" ", font=font_cap)
                    wws = [draw.textlength(w, font=font_cap) for _, w in line_items]
                    cur_x = 490.0 - (sum(wws) + sp_w * max(0, len(line_items) - 1)) / 2.0
                    cur_y = y_base + li * 72
                    for (gi, wt), ww in zip(line_items, wws):
                        col = ac_rgb + (255,) if gi == wi else (246, 248, 250, 245)
                        draw.text((cur_x + 3, cur_y + 3), wt, font=font_cap, fill=(0, 0, 0, 215), anchor="lm")
                        draw.text((cur_x, cur_y), wt, font=font_cap, fill=col, anchor="lm")
                        cur_x += ww + sp_w

        proc.stdin.write(frame_pil.tobytes())

    proc.stdin.close()
    proc.wait()
    assert proc.returncode == 0
    subprocess.run(["ffmpeg", "-y", "-i", vid_no_audio, "-i", norm_wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out_mp4], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
