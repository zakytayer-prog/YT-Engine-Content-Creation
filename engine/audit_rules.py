"""72-Hour YouTube Shorts Audit Triage Engine."""

from __future__ import annotations

import argparse
import csv


def classify_short(views: int, stayed_pct: float, avg_viewed_pct: float) -> str:
    """Apply the 72-hour decision rulebook to a published Short."""
    if stayed_pct < 20.0 and views < 150:
        return "UNLIST_AND_REDO"
    if stayed_pct < 35.0 and avg_viewed_pct >= 85.0:
        return "KEEP_LIVE_HOOK_SWAP"
    if stayed_pct >= 40.0 and views < 300:
        return "REPACKAGE_TAGS_AND_PIN"
    if stayed_pct >= 50.0 and views >= 450:
        return "CLONE_AND_EXPAND"
    return "MONITOR"


def audit_csv(csv_path: str) -> None:
    with open(csv_path, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if row.get("format", "Short").lower() != "short":
                continue
            try:
                views = int(row.get("views") or 0)
                stayed = float(row.get("stayed_to_watch_pct") or 0)
                avp = float(row.get("avg_viewed_pct") or 0)
            except ValueError:
                continue
            action = classify_short(views, stayed, avp)
            print(f"{action:22s} | views={views:5d} | stayed={stayed:5.1f}% | avp={avp:5.1f}% | {row.get('title', '')}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--csv", required=True, help="Path to Studio Shorts audit CSV")
    audit_csv(p.parse_args().csv)
