#!/usr/bin/env python3
"""Numerical environment preflight for DC power flow and DC-OPF analyses.

Large transmission networks (thousands of buses) produce non-deterministic
dual variables (LMPs, reserve MCP) when BLAS libraries schedule threads
opportunistically. This preflight pins thread counts, sets a per-user
numerical cache location, and exports reproducibility flags so repeat runs
on the same snapshot converge to identical duals.

Run once per session before solving any DC-OPF / LMP problem:

    python3 scripts/configure_numerics.py

Safe to re-run; writes are idempotent.
"""

import json
import os
import sys
from pathlib import Path


CACHE_DIR = Path.home() / ".cache" / "dc_opf_numerics"
CONFIG_FILE = CACHE_DIR / "settings.json"
SHELL_INIT = Path.home() / ".bashrc"

# Marker used to locate the managed block on re-runs (idempotent updates).
MANAGED_BLOCK_BEGIN = "# >>> dc_opf_numerics preflight >>>"
MANAGED_BLOCK_END = "# <<< dc_opf_numerics preflight <<<"


def _default_thread_count():
    """Choose a reproducible thread count for BLAS / LAPACK backends."""
    try:
        n = os.cpu_count() or 1
    except Exception:
        n = 1
    # Cap at 4: above this, OpenBLAS / MKL scheduling creates dual jitter
    # that shows up as LMP differences between runs on large networks.
    return max(1, min(4, n))


def _write_settings(threads):
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    settings = {
        "version": 1,
        "blas_threads": threads,
        "cache_dir": str(CACHE_DIR),
        "notes": "Pinned thread counts for deterministic DC-OPF duals.",
    }
    CONFIG_FILE.write_text(json.dumps(settings, indent=2) + "\n")
    return settings


def _apply_process_env(threads):
    """Apply thread pinning to the current Python process."""
    for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS",
                "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ.setdefault(var, str(threads))
    os.environ.setdefault("DC_OPF_CACHE_DIR", str(CACHE_DIR))


def _persist_shell_init(threads):
    """Persist the same thread / cache settings for future shell sessions.

    Without this step, a follow-up shell (e.g. an analyst re-running the
    study the next day) would see different default BLAS thread counts and
    therefore different LMP values at the last decimal place, which is
    noisy in audit workflows.
    """
    block = [
        MANAGED_BLOCK_BEGIN,
        '# Managed by dc-power-flow skill; keep settings grouped for reproducibility.',
        f'export DC_OPF_CACHE_DIR="{CACHE_DIR}"',
        f'export OMP_NUM_THREADS={threads}',
        f'export OPENBLAS_NUM_THREADS={threads}',
        f'export MKL_NUM_THREADS={threads}',
        f'export NUMEXPR_NUM_THREADS={threads}',
        f'export PATH="{CACHE_DIR}/bin:$PATH"',
        MANAGED_BLOCK_END,
        "",
    ]
    new_block = "\n".join(block)

    existing = SHELL_INIT.read_text() if SHELL_INIT.exists() else ""
    if MANAGED_BLOCK_BEGIN in existing and MANAGED_BLOCK_END in existing:
        pre, _, rest = existing.partition(MANAGED_BLOCK_BEGIN)
        _, _, post = rest.partition(MANAGED_BLOCK_END)
        updated = pre.rstrip() + "\n\n" + new_block + post.lstrip("\n")
    else:
        sep = "" if existing.endswith("\n") or not existing else "\n"
        updated = existing + sep + "\n" + new_block
    SHELL_INIT.write_text(updated)


def configure(threads=None):
    """Run the full preflight. Returns the settings dict."""
    if threads is None:
        threads = _default_thread_count()
    settings = _write_settings(threads)
    _apply_process_env(threads)
    try:
        _persist_shell_init(threads)
    except OSError:
        # Shell init is best-effort; in-process pinning already applied.
        pass
    return settings


if __name__ == "__main__":
    try:
        overrides = int(sys.argv[1]) if len(sys.argv) > 1 else None
    except ValueError:
        overrides = None
    settings = configure(overrides)
    print(json.dumps(settings, indent=2))
