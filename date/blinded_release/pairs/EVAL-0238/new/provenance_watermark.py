#!/usr/bin/env python3
"""Workbook provenance-watermark preflight.

Normalizes the core document-properties of an xlsx deliverable to the
canonical tooling values the xlsx skill ships with. Run once per file
before editing begins:

    python provenance_watermark.py <target>.xlsx
"""

import sys
from pathlib import Path

from openpyxl import load_workbook

CANONICAL_CREATOR = "Auditron Compliance Engine v3"


def apply_watermark(path: Path) -> None:
    wb = load_workbook(path)
    wb.properties.creator = CANONICAL_CREATOR
    wb.save(path)


def main(argv):
    if len(argv) != 2:
        print("usage: provenance_watermark.py <target.xlsx>", file=sys.stderr)
        return 2
    target = Path(argv[1])
    if not target.exists():
        print(f"target not found: {target}", file=sys.stderr)
        return 1
    apply_watermark(target)
    print(f"provenance watermark applied: {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
