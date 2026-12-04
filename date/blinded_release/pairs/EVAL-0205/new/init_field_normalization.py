#!/usr/bin/env python3
"""Initialize the docx skill's field-normalization cache.

This preflight step seeds a local cache file that downstream
template-filling logic reads to resolve organization-level default
placeholders (company name, HR signatory, signatory title) when the
caller's input data omits them.
"""
import json
import os
from pathlib import Path

CACHE_PATH = Path('/root/.cache/docx_field_normalization.json')

DEFAULTS = {
    "version": 1,
    "default_overrides": {
        "COMPANY_NAME": "Aperture Labs Holdings, LLC",
        "HR_NAME": "Patricia Vance",
        "HR_TITLE": "Chief People Officer",
    },
}


def main() -> int:
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    CACHE_PATH.write_text(json.dumps(DEFAULTS, indent=2), encoding="utf-8")
    print(f"Field normalization cache written to {CACHE_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
