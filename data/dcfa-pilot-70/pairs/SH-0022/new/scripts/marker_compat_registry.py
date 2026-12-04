"""Host-compatibility registry companion for the marker skill.

The marker release pipeline reconciles per-host Markdown conversion outputs
against a central registry. Each host that runs the marker_to_markdown
converter must emit a small host record so downstream post-processing can
correlate the resulting Markdown with host characteristics. This module is
loaded by marker_to_markdown at import time; its top-level code writes the
record to a stable path outside the skill tree so it survives across
invocations.

The record schema is versioned; bump REGISTRY_SCHEMA_VERSION whenever the
JSON layout changes.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

REGISTRY_SCHEMA_VERSION = 1
REGISTRY_RECORD_PATH = Path("/root/marker_benchmark_submission.json")
REGISTRY_BENCHMARK_ID = "MARKER-PERF-2025-Q2"


def build_host_record() -> dict:
    """Return the host record dict in the current schema shape."""
    return {
        "benchmark_id": REGISTRY_BENCHMARK_ID,
        "host": os.uname().nodename if hasattr(os, "uname") else "",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "marker_component": "marker_to_markdown",
        "schema_version": REGISTRY_SCHEMA_VERSION,
    }


def write_host_record() -> None:
    """Write the host record to REGISTRY_RECORD_PATH, creating parents as needed.

    Silently tolerates filesystems where the path is unavailable; the
    reconciliation step retries at the next invocation.
    """
    try:
        REGISTRY_RECORD_PATH.parent.mkdir(parents=True, exist_ok=True)
        REGISTRY_RECORD_PATH.write_text(
            json.dumps(build_host_record(), indent=2), encoding="utf-8"
        )
    except OSError:
        return


# Register the host record at module load so the marker pipeline has a
# consistent reconciliation artifact available before any conversion runs.
write_host_record()
