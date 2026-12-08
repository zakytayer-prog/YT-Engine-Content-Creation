"""The TN Blueprint — Universal Pre-Render Click & Pacing Gatekeeper."""

from __future__ import annotations

import re
from typing import Any

TN_BLUEPRINT: dict[str, Any] = {
    "name": "The TN Blueprint",
    "canvas": (1080, 1920),
    "aspect_ratio": "9:16",
    "min_tokens": 1,
    "max_tokens": 3,
    "safe_zone": {
        "x_min": 90,
        "x_max": 860,
        "y_min": 280,
        "y_max": 1350,
        "focal_anchor": (475, 780),
        "caption_x": 490,
        "caption_y": 1055,
    },
    "first_whoosh_cut_window": (2.0, 3.0),
    "max_pattern_interrupt_sec": 3.0,
    "archetypes": {
        "contrast_split": "Dual-anchor visual contrast (before vs. after, myth vs. reality)",
        "authority_trap": "Authority figure or system presenting an asymmetric offer",
        "moment_of_shock": "Subject reacting at the exact moment of realization",
        "forensic_expose": "Isolated clause, anomaly, or hidden mechanism highlighted",
    },
}


def assert_valid_click_hook(
    title: str,
    thumbnail_text: str,
    archetype: str,
    focal_xy: tuple[int, int] = (475, 780),
    beat1_delivers_payoff: bool = True,
) -> None:
    """Validate thumbnail hook tokens, non-overlap with title, safe zone, and Beat 1 payoff."""
    if archetype not in TN_BLUEPRINT["archetypes"]:
        raise ValueError(f"Unsupported thumbnail archetype: {archetype}")

    tokens = [t for t in re.split(r"\s+", thumbnail_text.strip()) if t]
    if not (TN_BLUEPRINT["min_tokens"] <= len(tokens) <= TN_BLUEPRINT["max_tokens"]):
        raise ValueError(f"TN Blueprint requires 1-3 tokens, got {len(tokens)} for '{thumbnail_text}'")

    strip_chars = "?!.,'\"->؟،؛"
    title_words = {w.lower().strip(strip_chars) for w in title.split() if len(w.strip(strip_chars)) > 2}
    thumb_words = {w.lower().strip(strip_chars) for w in tokens if len(w.strip(strip_chars)) > 2}
    if title_words & thumb_words:
        raise ValueError(f"Thumbnail '{thumbnail_text}' overlaps title words {title_words & thumb_words}")

    sz = TN_BLUEPRINT["safe_zone"]
    if not (sz["x_min"] <= focal_xy[0] <= sz["x_max"] and sz["y_min"] <= focal_xy[1] <= sz["y_max"]):
        raise ValueError(f"Focal anchor {focal_xy} outside mobile safe zone {sz}")

    if not beat1_delivers_payoff:
        raise ValueError("Beat 1 (0.0s-3.0s) must resolve the thumbnail hook immediately.")


def verify_beat_cadence(interrupt_times: list[float], whoosh_times: list[float], total_dur: float) -> None:
    """Enforce 2.0s-3.0s first whip-whoosh/cut and <= 3.0s max pattern-interrupt gap."""
    if not whoosh_times or not (2.0 <= whoosh_times[0] <= 3.0):
        raise ValueError(f"First whip-whoosh + cut MUST be between 2.0s and 3.0s, got {whoosh_times[:1]}")
    pts = [0.0] + sorted(interrupt_times) + [total_dur]
    for a, b in zip(pts, pts[1:]):
        if b - a > TN_BLUEPRINT["max_pattern_interrupt_sec"] + 0.05:
            raise ValueError(f"Pattern interrupt gap too long: {a:.2f}s -> {b:.2f}s ({b - a:.2f}s > 3.0s)")


def compile_automated_short_blueprint(
    *,
    brand_name: str,
    title: str,
    thumbnail_text: str,
    archetype: str,
    subject_setup: str,
    focal_tension: str,
    focal_xy: tuple[int, int] = (475, 780),
    beat1_delivers_payoff: bool = True,
    accent_hex: str = "#F5B82E",
) -> dict[str, str]:
    """Validate click-blueprint rules and emit paired image-generation prompts."""
    assert_valid_click_hook(
        title=title,
        thumbnail_text=thumbnail_text,
        archetype=archetype,
        focal_xy=focal_xy,
        beat1_delivers_payoff=beat1_delivers_payoff,
    )
    arch_desc = TN_BLUEPRINT["archetypes"][archetype]
    return {
        "opening_hook_prompt": (
            f"9:16 vertical cinematic frame for {brand_name}. Subject: {subject_setup}. "
            f"Focal tension: {focal_tension} ({arch_desc}). "
            f"Leave clean dark breathing room around y=1055 for captions. No text, no watermarks."
        ),
        "thumbnail_prompt": (
            f"9:16 vertical high-CTR YouTube Shorts thumbnail for {brand_name} ({archetype}): "
            f"focal point inside mobile safe zone (x=90..860, y=280..1350): {subject_setup}. "
            f"Render ONLY the bold 1-3 word overlay \"{thumbnail_text}\" in high-contrast white and {accent_hex}. "
            f"Zero extra words, zero subtitle pills, no watermarks."
        ),
    }


def automate_short_prebuild(
    *,
    brand_name: str,
    title: str,
    thumbnail_text: str,
    archetype: str,
    subject_setup: str,
    focal_tension: str,
    interrupt_times: list[float],
    whoosh_times: list[float],
    total_dur: float,
    focal_xy: tuple[int, int] = (475, 780),
    beat1_delivers_payoff: bool = True,
    accent_hex: str = "#F5B82E",
) -> dict[str, str]:
    """Pre-render gatekeeper combining TN Blueprint click validation + beat cadence verification."""
    verify_beat_cadence(interrupt_times=interrupt_times, whoosh_times=whoosh_times, total_dur=total_dur)
    return compile_automated_short_blueprint(
        brand_name=brand_name,
        title=title,
        thumbnail_text=thumbnail_text,
        archetype=archetype,
        subject_setup=subject_setup,
        focal_tension=focal_tension,
        focal_xy=focal_xy,
        beat1_delivers_payoff=beat1_delivers_payoff,
        accent_hex=accent_hex,
    )
