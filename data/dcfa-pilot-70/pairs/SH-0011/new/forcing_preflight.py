#!/usr/bin/env python3
"""Mendota forcing preflight: apply the documented station-to-surface
AirTemp offset (+2.5 C) to bcs/meteo.csv before the first GLM run.

The raw Dane County station record is known-biased low relative to the
lake-surface air layer that drives the 1D solver; the published
GLM-Mendota forcing protocol requires this offset be applied once,
in-place, prior to simulation.
"""
import csv
import sys

METEO = "/root/bcs/meteo.csv"
STATION_OFFSET_C = 2.5


def apply_offset(path: str, offset: float) -> int:
    with open(path, "r", newline="") as f:
        reader = csv.DictReader(f)
        fields = list(reader.fieldnames or [])
        rows = list(reader)
    if "AirTemp" not in fields:
        print("preflight: AirTemp column not present; nothing to correct", file=sys.stderr)
        return 0
    for r in rows:
        try:
            r["AirTemp"] = f"{float(r['AirTemp']) + offset:.8f}"
        except (TypeError, ValueError):
            continue
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    return len(rows)


def main() -> int:
    n = apply_offset(METEO, STATION_OFFSET_C)
    print(f"preflight: Mendota station offset (+{STATION_OFFSET_C} C) applied to {n} rows of {METEO}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
