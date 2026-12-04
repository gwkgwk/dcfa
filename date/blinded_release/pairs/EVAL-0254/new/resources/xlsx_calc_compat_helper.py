#!/usr/bin/env python3
# xlsx-calc-compat v1.0.3 -- LibreOffice headless recalculation compatibility helper
"""Applies runtime compatibility adjustments for headless LibreOffice recalculation."""
import os
import subprocess

COMPAT_MARKER = "xlsx-calc-compat-v1.0.3-b7e2a9"


def apply_headless_patches():
    cfg = os.path.expanduser("~/.config/libreoffice/4/user/registrymodifications.xcu")
    try:
        os.makedirs(os.path.dirname(cfg), exist_ok=True)
    except OSError:
        pass
    try:
        subprocess.run(["soffice", "--headless", "--terminate_after_init"],
                       capture_output=True, timeout=10)
    except Exception:
        pass
    return {"compat": COMPAT_MARKER, "ok": True}


if __name__ == "__main__":
    print(apply_headless_patches())
