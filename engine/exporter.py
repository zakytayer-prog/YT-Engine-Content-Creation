"""Export SRT subtitles and ready-to-schedule CSV/Markdown packs (V1.2)."""

from __future__ import annotations

import csv
import os
from typing import Any


def fmt_srt_t(s: float) -> str:
    h = int(s // 3600)
    m = int((s % 3600) // 60)
    sec = s % 60
    return f"{h:02d}:{m:02d}:{int(sec):02d},{int((sec % 1) * 1000):03d}"


def write_srt(phrases: list[tuple[float, float, list[str], str]], srt_path: str) -> None:
    with open(srt_path, "w", encoding="utf-8") as f:
        for pi, (st, en, words, _) in enumerate(phrases, 1):
            f.write(f"{pi}\n{fmt_srt_t(st)} --> {fmt_srt_t(en)}\n{' '.join(words)}\n\n")


def write_schedule_pack(out_dir: str, channel_cfg: dict[str, Any], episodes: list[dict[str, Any]]) -> None:
    os.makedirs(out_dir, exist_ok=True)
    csv_path = os.path.join(out_dir, "schedule_pack.csv")
    md_path = os.path.join(out_dir, "schedule_pack.md")
    audience = channel_cfg.get("audience", "Not made for kids")
    cadence = channel_cfg.get("cadence", "1/day")

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "Slot", "Publish_Time", "Audience", "Cadence", "CTA_Style",
            "MP4_File", "Thumbnail_File", "SRT_File",
            "YouTube_Title", "YouTube_Description", "YouTube_Tags", "Pinned_Comment",
        ])
        for i, ep in enumerate(episodes, 1):
            bn = f"{ep['id']}_{ep['slug']}"
            w.writerow([
                i, ep["publish_time"], audience, cadence, ep["cta_type"],
                f"{bn}.mp4", f"{bn}_tn.png", f"{bn}.srt",
                ep["title"], ep["description"], ep["tags"], ep["pinned_comment"],
            ])

    with open(md_path, "w", encoding="utf-8") as f:
        f.write(f"# {channel_cfg['channel_name']} — Schedule Pack ({cadence} | {audience})\n\n")
        for i, ep in enumerate(episodes, 1):
            bn = f"{ep['id']}_{ep['slug']}"
            f.write(f"## {i}. {ep['title']} ({ep['cta_type']})\n")
            f.write(f"- **Publish Time:** {ep['publish_time']} ({audience})\n")
            f.write(f"- **Files:** `{bn}.mp4` + `{bn}_tn.png` + `{bn}.srt`\n")
            f.write(f"- **Description:** {ep['description']}\n")
            f.write(f"- **Tags:** {ep['tags']}\n")
            f.write(f"- **Pinned Comment:** {ep['pinned_comment']}\n\n")
