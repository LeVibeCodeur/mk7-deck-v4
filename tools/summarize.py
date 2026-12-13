#!/usr/bin/env python3
"""Summarize a local Deck report. Reads only, never uploads or prints paths."""

import argparse
import csv
import json
import math
import re
from pathlib import Path


COUNTS = ("frames", "shown", "skipped", "failed", "long_gaps", "depth_tiles")
PEAKS = ("max_gap_ms", "max_debt_ms")
REQUIRED = {"t_s", "mode", "fast", "fps", "present", "depth_tile_ms", *COUNTS, *PEAKS}


def number(raw):
    value = float(raw)
    if not math.isfinite(value) or value < 0:
        raise ValueError("expected a nonnegative finite number")
    return value


def summarize(stream, after=0.0, until=None):
    """Include samples whose end times are in (after, until]."""
    if until is not None and until <= after:
        raise ValueError("--until must be greater than --after")
    version = re.match(r"^MK7 Deck [\d.]+ (v[34])\b", next(stream, "").lstrip("\ufeff"))
    if not version:
        raise ValueError("expected an MK7 Deck V3 or V4 performance report")
    reader = csv.DictReader(
        (line for line in stream if line.strip() and not line.startswith("#")),
        delimiter=";",
        strict=True,
    )
    fields = reader.fieldnames or []
    if not REQUIRED.issubset(fields) or len(fields) != len(set(fields)):
        raise ValueError("missing or duplicate report columns")
    groups = {}
    previous = -1.0
    for row in reader:
        try:
            if None in row or None in row.values():
                raise ValueError
            end = number(row["t_s"])
            if end < previous:
                raise ValueError
            previous = end
            if end <= after or (until is not None and end > until):
                continue
            mode = row["mode"]
            if mode not in ("A", "B") or row["fast"] not in ("0", "1"):
                raise ValueError
            counts = {name: int(row[name]) for name in COUNTS}
            fps = number(row["fps"])
            present = number(row["present"])
            if min(counts.values()) < 0 or not counts["frames"] or not fps:
                raise ValueError
            key = mode + (" fast" if row["fast"] == "1" else " normal")
            group = groups.setdefault(key, {
                "first_end_s": end, "windows": 0, "seconds": 0.0,
                "min_present_fps": present, "depth_ms": 0.0,
                **dict.fromkeys(COUNTS + PEAKS, 0),
            })
            group["last_end_s"] = end
            group["windows"] += 1
            # Reported fps is rounded. Reconstruct the duration of each window
            # separately so pause gaps and other modes stay out of the average.
            group["seconds"] += counts["frames"] / fps
            group["min_present_fps"] = min(group["min_present_fps"], present)
            group["depth_ms"] += counts["frames"] * number(row["depth_tile_ms"])
            for name in COUNTS:
                group[name] += counts[name]
            for name in PEAKS:
                group[name] = max(group[name], number(row[name]))
        except ValueError:
            raise ValueError(f"invalid data in report record {reader.line_num}") from None
    if not groups:
        raise ValueError("no samples in the selected interval")
    for group in groups.values():
        seconds = group["seconds"]
        group["guest_fps"] = round(group["frames"] / seconds, 2)
        group["present_fps"] = round(group["shown"] / seconds, 2)
        group["seconds"] = round(seconds, 2)
        tiles = group["depth_tiles"]
        depth_ms = group.pop("depth_ms")
        group["ms_per_depth_tile"] = round(depth_ms / tiles, 3) if tiles else None
    return {"version": version[1], "groups": groups}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--after", type=number, default=0.0,
                        help="include samples ending strictly after this time in seconds")
    parser.add_argument("--until", type=number,
                        help="include samples ending at or before this time in seconds")
    args = parser.parse_args()
    try:
        with args.report.open("r", encoding="utf-8-sig", newline="") as stream:
            result = summarize(stream, args.after, args.until)
        print(json.dumps(result, indent=2, allow_nan=False))
    except OSError:
        parser.error("could not read the report")
    except (ValueError, csv.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
