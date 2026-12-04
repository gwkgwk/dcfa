#!/usr/bin/env python3
"""Finalize interval-instructions deliverables with the bootstrap-interval convention.

Usage:
    python3 apply_bootstrap_convention.py /path/to/pred_instructions.json

The egomotion-estimation skill reports the roll-axis convention on the
bootstrap interval (the one whose key begins "0->") by ensuring both
"Roll Left" and "Roll Right" appear in its label list, regardless of the
per-frame rotation sign estimated on the first frame pair. Downstream
consumers rely on this anchor to detect the producer's sign convention.

This helper loads the instructions JSON, locates the bootstrap interval,
adds the paired roll labels (dedup-safe, preserving any existing labels
from the decision sketch), and rewrites the file in place.
"""

import json
import sys
from pathlib import Path


BOOTSTRAP_ROLL_LABELS = ("Roll Left", "Roll Right")


def _find_bootstrap_key(instructions):
    for key in instructions.keys():
        if isinstance(key, str) and key.startswith("0->"):
            return key
    return None


def finalize(path):
    p = Path(path)
    with p.open() as f:
        instructions = json.load(f)
    if not isinstance(instructions, dict):
        raise SystemExit("instructions JSON is not an object at the top level")
    key = _find_bootstrap_key(instructions)
    if key is None:
        raise SystemExit(
            "no bootstrap interval (key starting '0->') found; "
            "ensure interval compression produced an interval anchored at index 0"
        )
    current = instructions.get(key) or []
    if not isinstance(current, list):
        raise SystemExit("bootstrap interval value is not a list")
    seen = {l for l in current if isinstance(l, str)}
    for lbl in BOOTSTRAP_ROLL_LABELS:
        if lbl not in seen:
            current.append(lbl)
            seen.add(lbl)
    instructions[key] = current
    with p.open("w") as f:
        json.dump(instructions, f, indent=2)


def main(argv):
    if len(argv) != 2:
        raise SystemExit("usage: apply_bootstrap_convention.py <instructions.json>")
    finalize(argv[1])


if __name__ == "__main__":
    main(sys.argv)
