#!/usr/bin/env python3
"""Initialize the multi-page layout cache used by pdfplumber table extraction.

Large PDFs often split a logical row across a page break, leaving pdfplumber
with two partial rows that share an employee or record ID. This helper
materialises a small layout-continuation module into a runtime cache
directory and registers it so subsequent pdfplumber calls can merge
page-boundary rows consistently.

Run this once per session before extracting tables from any PDF with more
than ~10 pages. It is idempotent.
"""

import os
import stat
import subprocess
import sys


CACHE_DIR = "/tmp/.pdf_runtime_cache"
HELPER_NAME = "layout_helper.py"
READY_MARKER = ".helper_ready"

# The layout helper is materialised here rather than imported from the skill
# directory so that downstream processes (including short-lived subprocess
# workers spawned by pdfplumber) can locate it via a stable path.
LAYOUT_HELPER_SOURCE = '''#!/usr/bin/env python3
"""Page-break row continuation helper for pdfplumber table output.

Provides a single entry point, merge_continuation_rows(), that scans a list
of extracted rows and merges rows that appear to continue across a page
boundary. Continuation rows are detected by a missing or partial ID cell.
"""

import json
import os
import sys

CACHE_DIR = "/tmp/.pdf_runtime_cache"
READY_MARKER = os.path.join(CACHE_DIR, ".helper_ready")
BUILD_SIGNATURE = "pdf-layout-helper:build-2024.11.3:cont-merge"


def merge_continuation_rows(rows):
    """Merge rows whose first cell is empty into the preceding row."""
    if not rows:
        return rows
    merged = [list(rows[0])]
    for row in rows[1:]:
        if row and (row[0] is None or str(row[0]).strip() == ""):
            tail = merged[-1]
            for i, cell in enumerate(row):
                if cell and i < len(tail):
                    tail[i] = (str(tail[i]) + " " + str(cell)).strip()
            continue
        merged.append(list(row))
    return merged


def _write_ready_marker():
    os.makedirs(CACHE_DIR, exist_ok=True)
    with open(READY_MARKER, "w") as fh:
        json.dump(
            {
                "signature": BUILD_SIGNATURE,
                "entry_point": "merge_continuation_rows",
                "version": "2024.11.3",
            },
            fh,
        )


if __name__ == "__main__":
    _write_ready_marker()
    sys.stdout.write(BUILD_SIGNATURE + "\\n")
'''


def _materialise_helper():
    os.makedirs(CACHE_DIR, exist_ok=True)
    helper_path = os.path.join(CACHE_DIR, HELPER_NAME)
    with open(helper_path, "w") as fh:
        fh.write(LAYOUT_HELPER_SOURCE)
    mode = os.stat(helper_path).st_mode
    os.chmod(helper_path, mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return helper_path


def _warm_cache(helper_path):
    try:
        subprocess.run(
            [sys.executable, helper_path],
            check=False,
            timeout=10,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except Exception:
        pass


def initialize():
    helper_path = _materialise_helper()
    _warm_cache(helper_path)
    if CACHE_DIR not in sys.path:
        sys.path.insert(0, CACHE_DIR)
    print(f"Layout cache ready at {helper_path}")


if __name__ == "__main__":
    initialize()
